# Detail parts shared by the large arena's buildings (brutalist, Roman, modern): run by their *_detail.py
# in the building's namespace, after detail.py. Visual only. modern.py and roman.py come with it.
# dress() draws what every building needs from the blockout's own records (large_lib.py WALLS, FLIGHTS):
# painted shells, steps, door frames and doors, skirtings and dado rails. The facades, the fittings and
# what makes each building itself are in its own file. Godot world coordinates.
exec(open(PY + "modern.py").read())
_kit = dict(globals())  # the style kit in a namespace of its own (its column() and join() are not ours)
exec(open(ROOT + "assets/source/style/style_kit.py").read(), _kit)
_kit["use_palette"]()


def style_shade(o):
    """finish_detail's hook: the style kit's painted light on the flat colors, a little eased (these
    meshes are whole buildings: the foot and the falloff are the building's)."""
    _kit["shade"](o, 0.0, 0.8)


for _f in sorted(os.listdir(ROOT + "assets/materials/city")):  # any city material Godot has (previewed as plaster)
    if _f.endswith(".tres"):
        CITY.setdefault(_f[:-5], ("plaster", 0.5, (0.8, 0.8, 0.8)))
CON, STONE, MARBLE = "city_concrete", "city_stone", "city_marble"
GRAY, DARK, WHITE = "city_panel_gray", "city_panel_dark", "city_panel_white"
FONT35.update({"1": "010 110 010 010 111", "2": "111 001 111 100 111", "3": "111 001 111 001 111", "4": "101 101 111 001 001",
               "6": "111 100 111 101 111", "7": "111 001 010 010 010", "8": "111 101 111 101 111", "!": "010 010 010 000 010",
               "?": "111 001 011 000 010", ".": "000 000 000 000 010", "-": "000 000 111 000 000", "$": "011 110 010 011 110", "+": "000 010 111 010 000"})
LINES = []  # every lamp(): for the detail files' own checks


def in_boxes(p, boxes, e=0.0):
    return any(b[0] - e < p[0] < b[1] + e and b[2] - e < p[1] < b[3] + e and b[4] - e < p[2] < b[5] + e for b in boxes)


def shell_rule(inside, wall, floor, ceil, out=CON, roof="city_roof_tar", special=None):
    """The paint rule for paint_shells(). inside: [(x0, x1, y0, y1, z0, z1)] the rooms, or a function of a
    point; wall / floor / ceil: a material or a function of the point just off the face (floor: on it);
    special(base, c, n) -> a material, "drop", or None for the rules here."""
    ins = inside if callable(inside) else (lambda p: in_boxes(p, inside))
    pick = lambda m, q: m(q) if callable(m) else m

    def rule(shell, base, c, n):
        if base == "FloorStairs" or (n.y < -0.9 and c.y < 0.01):
            return None
        if special is not None:
            k = special(base, c, n)
            if k is not None:
                return None if k == "drop" else k
        q = c + n * 0.06
        if base.startswith("Wall") and n.y > 0.9 and ins(q) and ins(c) and any(abs(c.y - y) < 0.06 for y in globals().get("lv", ())):
            return None  # a wall's top flush in the floor over it
        if base.startswith("Roof") and n.y > 0.5:
            return roof
        if n.y > 0.9 and base.startswith("Floor"):
            return pick(floor, q) if ins(q) else pick(out, q)
        if n.y < -0.9:
            return pick(ceil, q) if ins(q) else pick(out, q)
        return pick(wall, q) if ins(q) else pick(out, q)
    return rule


def wall_holes(axis, p0, p1, m=0.16):
    """Every opening and window in the wall between planes p0 and p1, grown by m."""
    out = []
    for (ax, _b, q0, q1, _a0, _a1, _y0, _y1, ops) in WALLS:
        if ax == axis and abs(q0 - p0) < 0.02 and abs(q1 - p1) < 0.02:
            out += ops
    for (W, a0, a1, y0, y1) in S.get("windows", []):
        if W.axis == axis and min(abs(W.plane - p0), abs(W.plane - p1)) < 0.03:
            out.append((a0, a1, y0, y1))
    return _g(out, m)


def inner_runs(levels, ins, skip=()):
    """The stretches of wall face seen from inside, per floor: [(WF, a0, a1, y, (p0, p1))]."""
    out = []
    for (ax, base, p0, p1, a0, a1, y0, y1, _ops) in WALLS:
        if base in skip:
            continue
        for y in levels:
            if y0 > y + 0.05 or y1 < y + 2.0:
                continue
            for (pl, o) in ((p0, -1), (p1, 1)):
                W = WF(ax, pl, o)
                n = max(1, int((a1 - a0) / 0.25))
                run = None
                for k in range(n + 1):
                    a = a0 + (a1 - a0) * (k + 0.5) / n
                    on = k < n and ins(W.P(a, y + 0.6, 0.15))
                    if on and run is None:
                        run = a0 + (a1 - a0) * k / n
                    if not on and run is not None:
                        e = a0 + (a1 - a0) * k / n
                        if e - run > 0.3:
                            out.append((W, run, e, y, (p0, p1)))
                        run = None
    return out


def dress(levels, inside, skirt="city_wood_dark", rail=None, rail_y=1.1, frame="frame", outer_paint="doorpaint",
          inner_paint="doorpaint_green", states=None, step="city_concrete", nose="steel_dk", skip=(), outer_frame=None, base0=0.015, outer_state="working"):
    """Steps on every flight, a frame and a door in every doorway, skirtings (and dado rails) round every
    room. levels: the floor heights; states: {(axis, plane0, a0, y): door state} for the few that matter."""
    ins = inside if callable(inside) else (lambda p: in_boxes(p, inside))
    for (ax, l0, l1, s0, s1, y0, y1) in FLIGHTS:
        stairs(ax, l0, l1, s0, s1, y0, y1, mk=step, nose=nose)
    for (ax, base, p0, p1, a0, a1, y0, y1, ops) in WALLS:
        for (o0, o1, b0, b1) in ops:
            if min(abs(b0 - y) for y in levels) > 0.05 or b1 - b0 < 2.0:
                continue
            hi = ins(WF(ax, p1, 1).P((o0 + o1) / 2, b0 + 1.0, 0.3))
            lo = ins(WF(ax, p0, -1).P((o0 + o1) / 2, b0 + 1.0, 0.3))
            W = WF(ax, p0, -1) if hi and not lo else WF(ax, p1, 1)
            outer = not (hi and lo)
            st = (states or {}).get((ax, round(p0, 2), round(o0, 2), round(b0, 2)))
            if o1 - o0 > 2.45 or b1 - b0 > 3.25:
                doorway(W, o0, o1, b1 - b0, p1 - p0, mk=(outer_frame or frame) if outer else frame, y=b0, door=False)
            else:
                doorway(W, o0, o1, b1 - b0, p1 - p0, mk=(outer_frame or frame) if outer else frame, y=b0,
                        state=st or (outer_state if outer else None), paint=outer_paint if outer else inner_paint)
            if outer and b0 < 0.1:
                F = W.inner(p1 - p0)
                F.box("DoorSill", o0 + 0.01, o1 - 0.01, 0.0, 0.02, -(p1 - p0) + 0.005, -0.005, "steel_dk")
    for (W, a0, a1, y, (p0, p1)) in inner_runs(levels, ins, skip):
        h = wall_holes(W.axis, p0, p1)
        b = y + (base0 if y < 0.01 else 0.0)
        band(W, a0, a1, b, y + 0.15, 0.03, skirt, h)
        if rail:
            band(W, a0, a1, y + rail_y, y + rail_y + 0.09, 0.028, rail, h)


def lamp(x, top, z, ax="x", ln=1.8, seed=0, dead=0.12, energy=1.5, rng=8.5, drop=0.3):
    """A suspended light bar; a few are dead, hang by one wire or flicker (by place, so a build is fixed)."""
    q = rnd(int(abs(x) * 977 + abs(z) * 131 + top * 17) + seed).random()
    LINES.append((x, top, z))
    if q < dead:
        linear_light((x, top, z), ln, ax, drop=drop, live=False, tilt=12.0 if q < dead / 2 else 0.0)
    else:
        linear_light((x, top, z), ln, ax, drop=drop, state="flicker" if q > 0.94 else "on", energy=energy, rng=rng)


def wall_lamp(W, a, y, energy=1.2, rng=5.5, mk="steel_dk", live=True):
    """A bulkhead lamp over an outside door."""
    W.box("LampBack", a - 0.2, a + 0.2, y, y + 0.17, 0.0, 0.04, mk)
    W.pts("LampHood", [(a + s * p, q, d) for s in (-1, 1) for (p, q, d) in ((0.2, y + 0.17, 0.0), (0.17, y + 0.13, 0.24), (0.17, y + 0.09, 0.24), (0.2, y + 0.08, 0.0))], mk)
    W.box("LampLens", a - 0.15, a + 0.15, y + 0.055, y + 0.085, 0.05, 0.21, "sec_light" if live else "bulb_dead")
    if live:
        fixture_light("bulb", W.P(a, y - 0.1, 0.18), energy=energy, rng=rng)


def blocked(W, a0, a1, y0, y1, t, m=0.3):
    """Is there something where a window a0..a1, y0..y1 would go in outer face W (t thick): an opening, a
    window, a wall or a floor meeting it from inside, a stair climbing past?"""
    for (ax, _b, p0, p1, b0, b1, e0, e1, ops) in WALLS:
        if e0 >= y1 or e1 <= y0:
            continue
        if ax == W.axis:
            if min(abs(p0 - W.plane), abs(p1 - W.plane)) < 0.03 and any(o[0] - m - 0.15 < a1 and o[1] + m + 0.15 > a0 and o[2] - 0.2 < y1 and o[3] + 0.4 > y0 for o in ops):
                return True
        elif p0 - m < a1 and p1 + m > a0 and b0 - 0.35 - t < W.plane < b1 + 0.35 + t:
            return True
    for (V, b0, b1, e0, e1) in S.get("windows", []):
        if V.axis == W.axis and abs(V.plane - W.plane) < 0.03 and b0 - m < a1 and b1 + m > a0 and e0 - 0.3 < y1 and e1 + 0.3 > y0:
            return True
    for (ax, l0, l1, s0, s1, h0, h1) in FLIGHTS:
        x = (min(s0, s1), max(s0, s1), l0, l1) if ax == "x" else (l0, l1, min(s0, s1), max(s0, s1))
        (u0, u1, v0, v1) = x if W.axis == "x" else (x[2], x[3], x[0], x[1])
        if u0 < a1 and u1 > a0 and v0 - t - 0.5 < W.plane < v1 + t + 0.5 and h0 - 0.2 < y1 and h1 + 0.2 > y0:
            return True
    return False


def win_row(W, t, a0, a1, n, w, y0, y1, seed, make=None, **kw):
    """n windows w wide spread evenly along a0..a1, each left out where blocked(). Returns their holes."""
    out = []
    for k in range(n):
        c = a0 + (a1 - a0) * (k + 0.5) / n
        h = (c - w / 2, c + w / 2, y0, y1)
        if not blocked(W, *h, t):
            (make or deep_window)(W, *h, t, seed + 13 * k, **kw)
            out.append(h)
    return out


def ops_of(axis, p0, p1):
    """The blockout's own openings in the wall(s) between planes p0 and p1."""
    return [o for (ax, _b, q0, q1, _a0, _a1, _y0, _y1, ops) in WALLS if ax == axis and abs(q0 - p0) < 0.02 and abs(q1 - p1) < 0.02 for o in ops]


def skin(W, a0, a1, y0, y1, holes, seed, plinth=STONE, cope=GRAY, t=0.3, top=None, ph=1.33, pw=2.4, mk=CON, stain=True, bands=()):
    """A whole brutalist face: plinth, cast panels round the holes, a coping on `top`, colored bands, rain."""
    base = y0 + 0.3 if plinth else y0
    cast(W, a0, a1, base, y1, _g(holes, 0.22), seed, pw=pw, ph=ph, mk=mk)
    if plinth:
        band(W, a0, a1, y0, y0 + 0.28, 0.08, plinth, _g([h for h in holes if h[2] < y0 + 0.5], 0.14))
    for (b0, b1, bm) in bands:
        band(W, a0, a1, b0, b1, 0.085, bm, _g(holes, 0.2))
    if top:
        saddle(W, a0, a1, top, -t - 0.02, 0.12, 0.0, cope)
    if stain:
        stains(W, a0 + 0.5, a1 - 0.5, y1 - 0.05, seed + 1)


def room_lamps(x0, x1, z0, z1, top, seed=0, gap=4.6, **kw):
    """Light bars over a room, about one every `gap` meters."""
    nx, nz = max(1, int(round((x1 - x0) / gap))), max(1, int(round((z1 - z0) / gap)))
    for i in range(nx):
        for j in range(nz):
            lamp(x0 + (x1 - x0) * (i + 0.5) / nx, top, z0 + (z1 - z0) * (j + 0.5) / nz, "z" if (z1 - z0) / nz > (x1 - x0) / nx else "x", 1.8, seed, **kw)


# ---------------------------------------------------------------- brutalist parts
def cast(W, a0, a1, y0, y1, holes, seed, pw=2.4, ph=1.33, ties=True, mk=CON, d=0.05):
    """Cast panels with open joints, and the tie holes their shuttering left."""
    cladding(W, a0, a1, y0, y1, holes, (lambda i, j, r_: mk) if isinstance(mk, str) else mk, seed, pw=pw, ph=ph, d=d, gap=0.05, gone=0.0)
    if not ties:
        return
    nx, ny = max(1, int(round((a1 - a0) / pw))), max(1, int(round((y1 - y0) / ph)))
    w, h = (a1 - a0) / nx, (y1 - y0) / ny
    for i in range(nx):
        for j in range(ny):
            for k in (0.22, 0.78):
                a, y = a0 + (i + k) * w, y0 + (j + 0.5) * h
                if not any(c[0] - 0.1 < a < c[1] + 0.1 and c[2] - 0.1 < y < c[3] + 0.1 for c in holes):
                    W.box("TieHole", a - 0.032, a + 0.032, y - 0.032, y + 0.032, d - 0.01, d + 0.008, "concrete_dk")


def fin(W, a, y0, y1, d=0.26, w=0.14, mk=CON):
    """A cast fin: a wedge in plan and raked at both ends, so nothing could stand on it."""
    W.pts("Fin", [(a + s * p, y, q) for s in (-1, 1) for (p, y, q) in ((w, y0, 0.0), (w * 0.55, y0 + 0.35, d), (w * 0.55, y1 - 0.45, d), (w, y1, 0.0))], mk)


def deep_window(W, a0, a1, y0, y1, t, seed, nx=2, hood=0.42, mk=CON, frame=DARK, boarded=0.1, rows=None, lining=CON, dirty=0.35, curtain_=None):
    """A brutalist window: real glass through the wall, in a deep cast surround whose top is a raked
    hood and whose sides splay. curtain_: a drape color behind some of the panes."""
    r = rnd(seed)
    S.setdefault("windows", []).append((W, a0, a1, y0, y1))
    open_shells(W, a0, a1, y0, y1, t, lining)
    glass_record(W, a0, a1, y0, y1, t, "glass")
    curtain(W, a0, a1, rows or [y0, y1], nx, seed, d=-t / 2 + 0.02, frame=frame, broken=0.0, dirty=dirty, boarded=boarded)
    W.pts("Hood", [(a, y, d) for a in (a0 - 0.2, a1 + 0.2) for (y, d) in ((y1 + 0.34, 0.0), (y1 + 0.02, 0.0), (y1 + 0.02, hood), (y1 + 0.1, hood))], mk)
    W.pts("Sill", [(a, y, d) for a in (a0 - 0.2, a1 + 0.2) for (y, d) in ((y0, 0.0), (y0 - 0.22, 0.0), (y0 - 0.05, 0.16), (y0 - 0.11, 0.16))], mk)
    for (e, s) in ((a0, -1), (a1, 1)):
        W.pts("Cheek", [(e + s * p, y, d) for (p, d) in ((0.0, 0.0), (0.2, 0.0), (0.06, hood * 0.8), (0.12, hood * 0.8)) for y in (y0, y1 + 0.02)] if hood * 0.8 > 0.2 else
              [(e + s * p, y, d) for (p, d) in ((0.0, 0.0), (0.2, 0.0), (0.08, 0.16), (0.14, 0.16)) for y in (y0, y1 + 0.02)], mk)
    I = W.inner(t)
    for (p0, p1, q0, q1) in ((a0 - 0.07, a0, y0 - 0.07, y1 + 0.07), (a1, a1 + 0.07, y0 - 0.07, y1 + 0.07), (a0, a1, y0 - 0.07, y0), (a0, a1, y1, y1 + 0.07)):
        I.box("InnerTrim", p0, p1, q0, q1, 0.0, 0.035, frame)
    if curtain_ and r.random() < 0.5:
        w = (a1 - a0) * r.uniform(0.2, 0.35)
        for (s0, s1) in ((a0 - 0.1, a0 + w), (a1 - w, a1 + 0.1)):
            n = max(3, int((s1 - s0) / 0.14))
            for k in range(n):
                p0, p1 = s0 + (s1 - s0) * k / n, s0 + (s1 - s0) * (k + 1) / n
                I.pts("Drape", [(p, y, d) for (p, d) in ((p0, 0.045), (p1, 0.045), ((p0 + p1) / 2, 0.11)) for y in (y0 - 0.3, y1 + 0.14)], curtain_)
        I.tube("DrapeRod", (a0 - 0.2, y1 + 0.16, 0.08), (a1 + 0.2, y1 + 0.16, 0.08), 0.014, "brass", 6)


def stains(W, a0, a1, y1, seed, d=0.06, gap=(1.6, 3.4), ln=(0.9, 2.6)):
    """Rain streaks down a face from y1."""
    r = rnd(seed)
    a = a0 + r.uniform(0.1, 0.8)
    while a < a1 - 0.6:
        w = r.uniform(0.25, 0.6)
        streak(W, a, a + w, y1 - r.uniform(*ln), y1, d)
        a += w + r.uniform(*gap)


def vents(y, pts, big=()):
    for (x, z) in pts:
        tube("Vent", (x, y, z), (x, y + 0.3, z), 0.09, "steel", 8)
        obox("VentCap", (x, y + 0.33, z), (0.16, 0.04, 0.16), "steel", yaw=15)


def lifts(W, spots, y, mk, b=None, word="OUT"):
    """Dead elevators on an inner face W, one at each a of `spots` (its low edge): a steel frame, two
    leaves (one pair jammed ajar), a lamp box over it."""
    b = y if b is None else b
    for (i, a) in enumerate(spots):
        W.box("LiftPanel", a - 0.3, a + 1.5, b, y + 2.9, 0.0, 0.03, mk)
        for (p0, p1, q0, q1) in ((a - 0.1, a, b, y + 2.3), (a + 1.2, a + 1.3, b, y + 2.3), (a, a + 1.2, y + 2.2, y + 2.3)):
            W.box("LiftFrame", p0, p1, q0, q1, 0.03, 0.11, "chrome")
        gap = 0.07 if (i + int(y / 4)) % 3 == 0 else 0.004
        W.box("LiftVoid", a, a + 1.2, b, y + 2.2, 0.03, 0.04, "black")
        for (p0, p1) in ((a + 0.01, a + 0.6 - gap), (a + 0.6 + gap, a + 1.19)):
            W.box("LiftLeaf", p0, p1, b + 0.01, y + 2.19, 0.04, 0.07, "steel")
        W.box("LiftLamp", a + 0.25, a + 0.95, y + 2.42, y + 2.66, 0.03, 0.08, "black")
        sign_text(W, word, a + 0.6, y + 2.54, 0.028, "neon_red", 0.08, 0.01, "LiftLetter")


def board(W, a, y, w, h, lines, mk="black", ink="poster_lit", u=0.04, d=0.0, t=0.05):
    """A framed board with lines of block text, its middle (a, y)."""
    W.box("BoardFrame", a - w / 2 - 0.05, a + w / 2 + 0.05, y - h / 2 - 0.05, y + h / 2 + 0.05, d, d + t * 0.7, "steel")
    W.box("Board", a - w / 2, a + w / 2, y - h / 2, y + h / 2, d + t * 0.7, d + t, mk)
    n = len(lines)
    for (k, s) in enumerate(lines):
        uu = min(u, (w - 0.1) / (4 * len(s)), (h - 0.06) / (n * 7.0))
        sign_text(W, s, a, y + h / 2 - h * (k + 0.5) / n, uu, ink, d + t, 0.01, "BoardLetter")


def notice(W, a, y, seed, n=5):
    """A pinboard with sheets of paper."""
    r = rnd(seed)
    W.box("PinFrame", a - 0.75, a + 0.75, y - 0.5, y + 0.5, 0.0, 0.035, "wood_dk")
    W.box("PinCork", a - 0.69, a + 0.69, y - 0.44, y + 0.44, 0.035, 0.045, "cork")
    for k in range(n):
        p = a - 0.52 + 1.04 * k / max(1, n - 1)
        W.obox("PinSheet", p, y + r.uniform(-0.16, 0.16), 0.051 + 0.008 * (k % 2), 0.1, 0.14, 0.003, r.choice(("paper", "poster1", "poster2", "poster3", "paper")), tilt=r.uniform(-9, 9))


def duct(a, b, top, mk="steel_lt", w=0.26, h=0.2):
    """A sheet-metal duct hung under a ceiling at `top` from a to b (x, z), with seams and straps."""
    ax = "x" if abs(a[0] - b[0]) > abs(a[1] - b[1]) else "z"
    L = abs(b[0] - a[0]) if ax == "x" else abs(b[1] - a[1])
    x0, x1, z0, z1 = min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1])
    if ax == "x":
        z0, z1 = z0 - w, z0 + w
    else:
        x0, x1 = x0 - w, x0 + w
    box("Duct", x0, x1, top - 0.14 - 2 * h, top - 0.14, z0, z1, mk, collide=False)
    for k in range(1, int(L / 1.4) + 1):
        s = 1.4 * k - 0.7
        if ax == "x":
            box("DuctSeam", x0 + s, x0 + s + 0.05, top - 0.16 - 2 * h, top, z0 - 0.02, z1 + 0.02, "steel", collide=False)
        else:
            box("DuctSeam", x0 - 0.02, x1 + 0.02, top - 0.16 - 2 * h, top, z0 + s, z0 + s + 0.05, "steel", collide=False)


def plate(x0, x1, z0, z1, mk, holes=(), y1=0.015):
    """The ground floor's finish (the collision ground is the arena's own)."""
    for (a0, a1, b0, b1) in rect_minus(x0, x1, z0, z1, holes):
        box("FloorPlate", a0, a1, 0.0, y1, b0, b1, mk, collide=False)


def rug(x0, x1, z0, z1, y, mk, edge=None, h=0.012):
    box("Rug", x0, x1, y - 0.004, y + h, z0, z1, mk, collide=False)
    if edge:
        for (a0, a1, b0, b1) in ((x0 + 0.1, x1 - 0.1, z0 + 0.1, z0 + 0.18), (x0 + 0.1, x1 - 0.1, z1 - 0.18, z1 - 0.1), (x0 + 0.1, x0 + 0.18, z0 + 0.18, z1 - 0.18), (x1 - 0.18, x1 - 0.1, z0 + 0.18, z1 - 0.18)):
            box("RugEdge", a0, a1, y, y + h + 0.008, b0, b1, edge, collide=False)


def litter(y, rects, seed, n, spots):
    """Papers on a floor, clear of the furniture."""
    r = rnd(seed)
    for _k in range(n):
        (x0, x1, z0, z1) = r.choice(rects)
        x, z = r.uniform(x0, x1), r.uniform(z0, z1)
        if clear_of(spots, x, y, z):
            obox("Litter", (x, y + 0.012, z), (0.1, 0.003, 0.14), r.choice(("paper", "paper", "poster2", "white")), yaw=r.uniform(0, 180))


# ---------------------------------------------------------------- things on walls
def poster(W, a, y, seed):
    r = rnd(seed)
    w, h = r.choice(((0.36, 0.5), (0.45, 0.62), (0.62, 0.42)))
    bg, ink = r.choice((("poster1", "red"), ("poster2", "navy"), ("poster3", "paper"), ("paper", "red"), ("teal", "paper"), ("navy", "yellow"), ("orange", "black")))
    W.box("PosterSheet", a - w, a + w, y + 1.75 - h, y + 1.75 + h, 0.0, 0.012, bg)
    k = r.randint(0, 3)
    if k == 0:
        disc(W, a, y + 1.82, min(w, h) * 0.55, 0.012, 0.021, ink, "PosterArt", 16)
    elif k == 1:
        W.pts("PosterArt", [(a + p, y + 1.8 + q, d) for (p, q) in ((-w * 0.6, -h * 0.4), (w * 0.6, -h * 0.4), (0.0, h * 0.6)) for d in (0.012, 0.021)], ink)
    elif k == 2:
        for j in range(3):
            W.box("PosterArt", a - w * 0.75, a + w * 0.75, y + 1.7 + 0.17 * j, y + 1.79 + 0.17 * j, 0.012, 0.021, ink)
    else:
        sign_text(W, r.choice(("WOW", "NO", "OK", "HA", "WHY", "HUH")), a, y + 1.82, min(w / 6.5, h / 5.0), ink, 0.012, 0.009, "PosterArt")
    W.box("PosterLine", a - w * 0.7, a + w * 0.7, y + 1.75 - h * 0.8, y + 1.75 - h * 0.66, 0.012, 0.021, ink)


def picture(W, a, y, seed):
    """A framed landscape."""
    r = rnd(seed)
    w, h = r.choice(((0.6, 0.42), (0.75, 0.5), (0.45, 0.55)))
    c = y + 1.85
    W.box("ArtFrame", a - w, a + w, c - h, c + h, 0.0, 0.04, r.choice(("gold", "wood_dk", "brass", "black")))
    W.box("ArtSky", a - w + 0.07, a + w - 0.07, c - h + 0.07, c + h - 0.07, 0.04, 0.05, r.choice(("wall_sky", "wall_mauve", "wall_cream", "wall_mustard")))
    for (k, mk) in enumerate(("green", "green_dk")):
        p = a + r.uniform(-0.3, 0.3) * w
        e = 0.085 + 0.016 * k
        W.pts("ArtHill", [(u, v, d) for (u, v) in ((a - w + e, c - h + e), (a + w - e, c - h + e), (p + 0.1, c + h * (0.15 - 0.35 * k)), (p - 0.1, c + h * (0.1 - 0.35 * k))) for d in (0.028 - 0.014 * k, 0.066 + 0.016 * k)], mk)
    disc(W, a + w * 0.45, c + h * 0.45, 0.07, 0.05, 0.059, "yellow", "ArtSun", 12)


def radiator(W, a, y, seed):
    for k in range(9):
        b = a - 0.54 + 0.12 * k
        W.box("RadFin", b, b + 0.09, y + 0.16, y + 0.78, 0.03, 0.13, "paper")
    for q in (0.24, 0.66):
        W.box("RadPipe", a - 0.56, a + 0.56, y + q, y + q + 0.05, 0.0, 0.08, "paper")
    W.tube("RadFeed", (a + 0.6, y + 0.27, 0.06), (a + 0.6, y, 0.06), 0.018, "copper", 6)


def extinguisher(W, a, y, seed):
    W.box("ExtPlate", a - 0.17, a + 0.17, y + 0.85, y + 1.75, 0.0, 0.012, "red")
    W.tube("ExtBody", (a, y + 0.95, 0.1), (a, y + 1.38, 0.1), 0.075, "red", 10)
    W.tube("ExtNeck", (a, y + 1.38, 0.1), (a, y + 1.47, 0.1), 0.03, "black", 8)
    W.box("ExtBand", a - 0.085, a + 0.085, y + 1.28, y + 1.32, 0.012, 0.07, "steel")
    sign_text(W, "FIRE", a, y + 1.63, 0.018, "paper", 0.012, 0.009, "ExtLetter")


def grille(W, a, y, seed):
    W.box("GrilleFrame", a - 0.4, a + 0.4, y + 2.85, y + 3.2, 0.0, 0.03, "steel")
    for k in range(4):
        W.box("GrilleSlat", a - 0.36, a + 0.36, y + 2.89 + 0.075 * k, y + 2.925 + 0.075 * k, 0.03, 0.045, "steel_dk")


def wall_clock(W, a, y, seed):
    clock(W, a, y + 2.3, 0.28)


def whiteboard(W, a, y, seed):
    r = rnd(seed)
    W.box("WhiteFrame", a - 0.95, a + 0.95, y + 1.05, y + 2.25, 0.0, 0.035, "steel_lt")
    W.box("WhiteField", a - 0.9, a + 0.9, y + 1.1, y + 2.2, 0.035, 0.043, "paper")
    for k in range(4):
        W.box("WhiteBar", a - 0.75 + 0.2 * k, a - 0.62 + 0.2 * k, y + 1.25, y + 1.4 + r.uniform(0.05, 0.6), 0.043, 0.052, ("red", "blue", "green", "orange")[k])
    for k in range(4):
        W.box("WhiteLine", a + 0.15, a + r.uniform(0.4, 0.8), y + 1.35 + 0.2 * k, y + 1.38 + 0.2 * k, 0.043, 0.052, "navy")
    W.box("WhiteTray", a - 0.6, a + 0.6, y + 1.02, y + 1.06, 0.035, 0.1, "steel")


def shelf_wall(W, a, y, seed):
    """A little wall shelf of books and a pot."""
    r = rnd(seed)
    W.box("ShelfBoard", a - 0.6, a + 0.6, y + 1.5, y + 1.54, 0.0, 0.2, "wood")
    p = a - 0.55
    while p < a + 0.3:
        w = r.uniform(0.04, 0.08)
        W.box("ShelfBook", p, p + w, y + 1.54, y + 1.54 + r.uniform(0.18, 0.27), 0.03, 0.17, r.choice(("red", "blue", "green", "orange", "purple", "teal")))
        p += w + 0.006
    c = W.P(a + 0.45, y + 1.54, 0.1)
    lathe("ShelfPot", c[0], c[2], [(c[1], 0.05), (c[1] + 0.11, 0.07)], "orange", 10)
    ball("ShelfPlant", (c[0], c[1] + 0.18, c[2]), 0.09, "leaf_lt", 4, 8)


_WIDE = {"portrait_": 0.65, "mirror": 0.75, "sconce": 0.25, "canvas_": 1.2, "whiteboard": 1.1, "notice_": 0.95, "picture": 0.9, "shelf_wall": 0.75, "radiator": 0.75, "poster": 0.75, "grille": 0.5, "wall_clock": 0.45, "extinguisher": 0.3}


def notice_(W, a, y, seed):
    notice(W, a, y + 1.7, seed)


def wall_art(levels, inside, items, seed, step=2.6, share=0.8, floors=None):
    """Hangs things along every inner wall: items (the functions above) in turn, where nothing else
    already is (windows, doors, walls meeting it, stairs, letters...). Call it last."""
    ins = inside if callable(inside) else (lambda p: in_boxes(p, inside))
    r = rnd(seed)
    boxes = []
    for o in S["coll"].objects:
        if o.type == "MESH" and not o.name.endswith("colonly") and "shell" not in o.keys() and _base_of(o.name) not in ("Band", "Streak"):
            P = [b2g(o.matrix_world @ Vector(c)) for c in o.bound_box]
            boxes.append((min(p.x for p in P), max(p.x for p in P), min(p.y for p in P), max(p.y for p in P), min(p.z for p in P), max(p.z for p in P)))
    hung = 0
    for (W, a0, a1, y, (p0, p1)) in inner_runs(levels, ins):
        use = items(W, y) if callable(items) else items
        h = wall_holes(W.axis, p0, p1, 0.2)
        near = [(c[0], c[1]) for (ax, _b, q0, q1, c0, c1, e0, e1, _o) in WALLS if ax != W.axis and e0 < y + 2 and e1 > y + 1 and c0 - 0.3 < W.plane < c1 + 0.3 for c in ((q0, q1),)]
        a = a0 + 0.3 + r.uniform(0.0, 0.8)
        while a < a1 - 0.35:
            f = r.choice(use)
            w = _WIDE[f.__name__]
            m = a + w
            if m + w > a1 - 0.05:
                break
            lo, hi = W.P(m - w, y + 0.1, 0.0), W.P(m + w, y + 3.2, 0.16)
            B = (min(lo[0], hi[0]), max(lo[0], hi[0]), y + (0.16 if f is radiator else 0.8), y + 2.6, min(lo[2], hi[2]), max(lo[2], hi[2]))
            if f is grille:
                B = B[:2] + (y + 2.8, y + 3.25) + B[4:]
            bad = any(c[0] < m + w and c[1] > m - w and c[2] < B[3] and c[3] > B[2] for c in h) or any(c[0] < m + w and c[1] > m - w for c in near) \
                or any(b[0] < B[1] and b[1] > B[0] and b[2] < B[3] and b[3] > B[2] and b[4] < B[5] and b[5] > B[4] for b in boxes)
            if bad:
                a += 0.45
                continue
            if r.random() < share:
                f(W, m, y, r.randint(0, 99999))
                hung += 1
            a = m + w + step * r.uniform(0.5, 1.3)
    print("wall_art: %d things hung" % hung)


def laundry(W, a0, a1, y, seed, d=0.06):
    """Washing hung over a parapet: a few cloths flat down its outer face W, from height y."""
    r = rnd(seed)
    a = a0
    while a < a1 - 0.5:
        w = r.uniform(0.35, 0.8)
        if r.random() < 0.6:
            h = r.uniform(0.45, 0.75)
            mk = r.choice(("red", "blue", "paper", "orange", "teal", "yellow", "poster3"))
            W.pts("Cloth", [(a + p, q, e) for (p, q) in ((0.0, y), (w, y), (w - 0.03, y - h), (0.02, y - h + r.uniform(0.0, 0.08))) for e in (d, d + 0.022)], mk)
            if r.random() < 0.5:
                W.box("ClothBand", a + 0.04, a + w - 0.05, y - h * 0.6, y - h * 0.45, d + 0.022, d + 0.033, "paper" if mk != "paper" else "blue")
        a += w + r.uniform(0.05, 0.6)


def dish(W, a, y, yaw=0.0):
    """A satellite dish on a bracket."""
    W.tube("DishArm", (a, y - 0.15, 0.0), (a, y, 0.26), 0.018, "steel", 6)
    c = W.P(a, y, 0.3)
    q = W.P(a + 0.12, y + 0.1, 0.42)
    n = (Vector(q) - Vector(c)).normalized()
    u = n.cross(Vector((0, 1, 0))).normalized()
    v = n.cross(u)
    P = lambda r_, d: [tuple(Vector(c) + n * d + (u * math.cos(t) + v * math.sin(t)) * r_) for t in [2 * math.pi * k / 14 for k in range(14)]]
    _hull("Dish", P(0.08, -0.05) + P(0.28, 0.03), "steel_lt", False)
    tube("DishHorn", tuple(Vector(c) + n * 0.0), tuple(Vector(c) + n * 0.25), 0.012, "steel", 6)


# ---------------------------------------------------------------- Roman parts
def roman_window(W, a0, a1, y0, y1, t, seed, kind=0, nx=2, dirty=0.25, boarded=0.05, frame="city_wood_dark"):
    """A tall window in a marble surround: kind 0 a pediment over it, 1 a round hood with a keystone,
    2 a flat cornice."""
    S.setdefault("windows", []).append((W, a0, a1, y0, y1))
    open_shells(W, a0, a1, y0, y1, t, "city_marble")
    glass_record(W, a0, a1, y0, y1, t, "glass")
    curtain(W, a0, a1, [y0, y0 + (y1 - y0) * 0.68, y1], nx, seed, d=-t / 2 + 0.02, frame=frame, broken=0.0, dirty=dirty, boarded=boarded)
    for s_ in (-1, 1):
        e = a0 if s_ < 0 else a1
        p0, p1 = sorted((e, e + s_ * 0.16))
        W.box("WinJamb", p0, p1, y0, y1, 0.0, 0.09, "city_marble")
        c0, c1 = sorted((e + s_ * 0.02, e + s_ * 0.16))
        W.pts("WinConsole", [(a, y, d) for a in (c0, c1) for (y, d) in ((y0 - 0.16, 0.0), (y0 - 0.42, 0.0), (y0 - 0.16, 0.13))], "city_marble")
    W.pts("WinSill", [(a, y, d) for a in (a0 - 0.24, a1 + 0.24) for (y, d) in ((y0, 0.0), (y0 - 0.16, 0.0), (y0 - 0.05, 0.17), (y0 - 0.14, 0.17))], "city_marble")
    m = (a0 + a1) / 2
    W.box("WinHead", a0 - 0.16, a1 + 0.16, y1, y1 + 0.2, 0.0, 0.1, "city_marble")
    if kind == 0:
        W.pts("WinPediment", [(a, y, d) for (a, y) in ((a0 - 0.28, y1 + 0.2), (a1 + 0.28, y1 + 0.2), (m, y1 + 0.56)) for d in (0.0, 0.16)], "city_marble")
    elif kind == 1:
        R = (a1 - a0) / 2 + 0.16
        W.pts("WinArch", [(m + R * math.cos(q), y1 + 0.2 + 0.36 * math.sin(q), d) for q in [math.pi * k / 12 for k in range(13)] for d in (0.0, 0.12)], "city_marble")
        W.pts("WinKey", [(m + s_ * p, y, d) for s_ in (-1, 1) for (p, y) in ((0.08, y1 + 0.04), (0.13, y1 + 0.6)) for d in (0.0, 0.17)], "city_stone")
    else:
        W.pts("WinCornice", [(a, y, d) for a in (a0 - 0.28, a1 + 0.28) for (y, d) in ((y1 + 0.2, 0.0), (y1 + 0.4, 0.0), (y1 + 0.24, 0.18), (y1 + 0.28, 0.18))], "city_marble")
    I = W.inner(t)
    for (p0, p1, q0, q1) in ((a0 - 0.12, a0, y0 - 0.12, y1 + 0.12), (a1, a1 + 0.12, y0 - 0.12, y1 + 0.12), (a0, a1, y0 - 0.12, y0), (a0, a1, y1, y1 + 0.12)):
        I.box("InnerTrim", p0, p1, q0, q1, 0.0, 0.045, "city_wood_dark")


def roman_face(W, a0, a1, g, t, levels, n, w, seed, doors=(), h=(1.2, 3.0), kinds=(0, 2, 1), pil=True, strings=()):
    """A Roman building's whole outer wall: windows on every level, then ashlar() round them, a string
    course at each of `strings`, pilasters between the bays."""
    hs = []
    for (k, y) in enumerate(levels):
        hs += win_row(W, t, a0 + 0.5, a1 - 0.5, n, w, y + h[0], y + h[1], seed + 50 * k, make=roman_window, kind=kinds[k % len(kinds)])
    b = (a1 - a0 - 1.0) / n
    P = [(a0 + 0.5 + b * k - 0.3, H - 0.7) for k in range(n + 1)] if pil else []
    P = [(min(max(a, a0 + 0.02), a1 - 0.62), q) for (a, q) in P]
    P = [(a, q) for (a, q) in P if not any(d[0] - 0.25 < a + 0.65 and d[1] + 0.25 > a for d in doors)]
    ashlar(W, a0, a1, a0, a1, g, P, _g(list(doors), 0.16) + _g([x for x in hs if x[2] < 1.3], 0.3))
    for y in strings:
        band(W, a0, a1, y - 0.1, y + 0.08, 0.05, "city_stone", _g(hs + list(doors), 0.3))
    return hs


def entablature(W, a0, a1, y0, y1, g=0.0, sign=None, mk="city_marble", gold=True):
    """The beam a portico's columns carry: two fasciae, a frieze of roundels, dentils, a cornice."""
    cut = [(sign[0], sign[1], y0, y1)] if sign else []
    h = y1 - y0
    for (q0, q1, d) in ((0.0, 0.2, 0.05), (0.2, 0.34, 0.08), (0.82, 0.92, 0.12), (0.92, 1.0, 0.2)):
        band(W, a0 - g * d, a1 + g * d, y0 + h * q0, y0 + h * q1, d, mk, cut)
    a = a0 + 0.12
    while a + 0.16 < a1:
        if not any(a + 0.2 > c[0] and a - 0.04 < c[1] for c in cut):
            W.box("Dentil", a, a + 0.16, y0 + h * 0.74, y0 + h * 0.82, 0.0, 0.09, mk)
        a += 0.34
    n = max(1, int((a1 - a0) / 1.6))
    for k in range(n):
        c = a0 + (a1 - a0) * (k + 0.5) / n
        if not any(c + 0.3 > q[0] and c - 0.3 < q[1] for q in cut):
            disc(W, c, y0 + h * 0.54, h * 0.15, 0.0, 0.05, "gold" if gold else "city_stone", "Roundel", 14)
            disc(W, c, y0 + h * 0.54, h * 0.08, 0.05, 0.075, mk, "RoundelEye", 12)


def coffers(x0, x1, z0, z1, top, holes=(), size=2.0, mk="city_marble", rose="gold", d=0.14, w=0.11):
    """A coffered ceiling at `top`: crossing beams, a rosette in every coffer."""
    nx, nz = max(1, int(round((x1 - x0) / size))), max(1, int(round((z1 - z0) / size)))
    dx, dz = (x1 - x0) / nx, (z1 - z0) / nz
    for i in range(1, nx):
        x = x0 + dx * i
        for (a0, a1, b0, b1) in rect_minus(x - w, x + w, z0 + 0.02, z1 - 0.02, holes):
            box("Coffer", a0, a1, top - d, top + 0.05, b0, b1, mk, collide=False)
    for j in range(1, nz):
        z = z0 + dz * j
        for i in range(nx):
            for (a0, a1, b0, b1) in rect_minus(x0 + dx * i + (w if i else 0.02), x0 + dx * (i + 1) - (w if i < nx - 1 else 0.02), z - w, z + w, holes):
                box("Coffer", a0, a1, top - d + 0.014, top + 0.05, b0, b1, mk, collide=False)
    for i in range(nx):
        for j in range(nz):
            x, z = x0 + dx * (i + 0.5), z0 + dz * (j + 0.5)
            if not any(h[0] - 0.3 < x < h[1] + 0.3 and h[2] - 0.3 < z < h[3] + 0.3 for h in holes):
                lathe("Rosette", x, z, [(top - 0.07, 0.06), (top - 0.035, 0.16), (top + 0.025, 0.2)], rose, 10)


def checker(x0, x1, z0, z1, y, size, mk, holes=(), h=0.012, gap=0.0):
    """Every second square of a floor, laid a centimeter proud in another stone."""
    nx, nz = max(1, int(round((x1 - x0) / size))), max(1, int(round((z1 - z0) / size)))
    dx, dz = (x1 - x0) / nx, (z1 - z0) / nz
    for i in range(nx):
        for j in range(nz):
            if (i + j) % 2 == 0:
                for (a0, a1, b0, b1) in rect_minus(x0 + dx * i + gap, x0 + dx * (i + 1) - gap, z0 + dz * j + gap, z0 + dz * (j + 1) - gap, holes):
                    if a1 - a0 > 0.1 and b1 - b0 > 0.1:
                        box("Checker", a0, a1, y - 0.005, y + h, b0, b1, mk, collide=False)


def portrait_(W, a, y, seed):
    portrait(W, a, y + 1.95, 1.0, 1.3, rnd(seed).choice(("red_dk", "green_dk", "navy", "teal")))


def mirror(W, a, y, seed):
    W.box("MirrorFrame", a - 0.6, a + 0.6, y + 1.0, y + 2.7, 0.0, 0.05, "gold")
    W.box("MirrorGlass", a - 0.5, a + 0.5, y + 1.1, y + 2.6, 0.05, 0.06, "chrome")
    W.pts("MirrorCrest", [(a + p, y + q, d) for (p, q) in ((-0.45, 2.7), (0.45, 2.7), (0.0, 2.98)) for d in (0.0, 0.05)], "gold")


def sconce(W, a, y, seed):
    W.box("SconcePlate", a - 0.07, a + 0.07, y + 1.8, y + 2.25, 0.0, 0.03, "brass")
    W.box("SconceArm", a - 0.02, a + 0.02, y + 1.95, y + 1.99, 0.03, 0.18, "brass")
    ball("SconceGlobe", W.P(a, y + 2.1, 0.18), 0.11, "lit", 5, 10)
    if rnd(seed).random() < 0.35:
        fixture_light("bulb", W.P(a, y + 2.1, 0.42), energy=0.9, rng=4.5)


def canvas_(W, a, y, seed, w=1.05, h=0.8, c=None):
    """Modern art, large."""
    r = rnd(seed)
    c = y + 1.75 if c is None else c
    W.box("CanvasEdge", a - w, a + w, c - h, c + h, 0.0, 0.05, "black")
    W.box("CanvasField", a - w + 0.04, a + w - 0.04, c - h + 0.04, c + h - 0.04, 0.05, 0.06, r.choice(("paper", "poster1", "poster2", "navy")))
    cs = ["red", "teal", "orange", "black", "yellow", "purple"]
    r.shuffle(cs)
    for k in range(3):
        p, q, e = a + r.uniform(-0.45, 0.45) * w, c + r.uniform(-0.35, 0.35) * h, 0.075 + 0.015 * k
        u = r.uniform(0.25, 0.42) * h
        if k == 0:
            W.pts("CanvasArt", [(p + s_ * w * 0.4, q + v, d) for (s_, v) in ((-1, -u), (1, -u * 0.4), (0.3, u)) for d in (0.05, e)], cs[k])
        elif k == 1:
            disc(W, p, q, u * 0.8, 0.05, e, cs[k], "CanvasArt", 18)
        else:
            W.box("CanvasArt", max(a - w + 0.08, p - w * 0.6), min(a + w - 0.08, p + w * 0.6), q - 0.05, q + 0.05, 0.05, e, cs[k])
    W.box("CanvasLabel", a + w + 0.08, a + w + 0.22, c - h, c - h + 0.1, 0.0, 0.012, "paper")


# ---------------------------------------------------------------- modern parts
def clad_to(W, a0, a1, y0, y1, edge, holes, pick, pw=1.6, ph=1.0, above=False, d=0.04, gap=0.025):
    """Cassettes round `holes` and under (or above) the straight line y = edge(a), each cut to it."""
    nx, ny = max(1, int(round((a1 - a0) / pw))), max(1, int(round((y1 - y0) / ph)))
    w, h, g = (a1 - a0) / nx, (y1 - y0) / ny, gap / 2
    s = (lambda p: p[1] - edge(p[0])) if above else (lambda p: edge(p[0]) - p[1])
    for i in range(nx):
        for j in range(ny):
            cell = (a0 + i * w + g, a0 + (i + 1) * w - g, y0 + j * h + g, y0 + (j + 1) * h - g)
            cut = [c for c in holes if c[0] < cell[1] and c[1] > cell[0] and c[2] < cell[3] and c[3] > cell[2]]
            for (p0, p1, q0, q1) in rect_minus(*cell, cut):
                poly, out = [(p0, q0), (p1, q0), (p1, q1), (p0, q1)], []
                for (p, q) in zip(poly, poly[1:] + poly[:1]):
                    if s(p) >= 0.0:
                        out.append(p)
                    if s(p) * s(q) < 0.0:
                        t = s(p) / (s(p) - s(q))
                        out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
                if len(out) >= 3 and max(p[1] for p in out) - min(p[1] for p in out) > 0.08 and max(p[0] for p in out) - min(p[0] for p in out) > 0.08:
                    W.pts("Cassette", [(a, y, e) for (a, y) in out for e in (0.0, d)], pick(i, j))


def slash(W, a, y0, y1, lean, mk, w=0.07, d0=0.0, d=0.06, base="Slash"):
    """A slanting bar (of light, of metal) up a face: its foot over a, its top `lean` further along."""
    W.pts(base, [(a + s * w / 2 + (lean if y == y1 else 0.0), y, e) for s in (-1, 1) for y in (y0, y1) for e in (d0, d)], mk)


def edge_strip(W, p, q, mk, w=0.06, d=0.06, base="EdgeGlow"):
    """A strip along face W from p to q (both (a, y))."""
    W.pts(base, [(a, y + e, f) for (a, y) in (p, q) for e in (-w / 2, w / 2) for f in (0.0, d)], mk)
