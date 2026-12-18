# SUDS-O-MAT, the hand-shaped parts (run from blockout_py/laundromat_detail.py after bldkit.py): a
# 1950s laundromat faced in sky blue glazed tile with soap bubbles laid in it, washboards for
# pilasters, and two flats in butter yellow clapboard over it, the paint peeling off. Inside every
# room has its own finish: tile and painted board, block, beadboard, wallpaper, knotty boards. Same
# collision as before. World coordinates, meters.
COLORS.update(roles({
    "l_sky": "sky", "l_sky2": "wall_sky", "l_sky3": "denim", "l_nv": "trim_navy", "l_nv2": "navy", "l_wh": "plaster_white", "l_tw": "trim_white",
    "l_cr": "wall_cream", "l_ye": "brass", "l_ye2": "wall_mustard", "l_ye3": "amber", "l_gw": "stone_dk", "l_gw2": "stone", "l_wd": "wood", "l_wdk": "wood_dk", "l_wlt": "wood_lt",
    "l_ca": "caramel", "l_co": "copper", "l_st": "steel", "l_sd": "steel_dk", "l_sl": "steel_lt", "l_ch": "chrome", "l_gm": "gunmetal", "l_bk": "black", "l_rb": "rubber",
    "l_rd": "red", "l_rdk": "red_dk", "l_or": "orange", "l_gn": "trim_green", "l_pt": "patina", "l_ptl": "patina_lt", "l_pk": "wall_mauve", "l_tc": "wall_terracotta",
    "l_ma": "maroon", "l_pa": "paper", "l_cd": "concrete_dk", "l_cn": "concrete", "l_in": "soil", "l_br": "brass", "l_cb": "cardboard", "l_lv": "lilac",
    "l_gl": "glass_paint", "l_bi": "brick", "l_bd": "brick_dk", "l_mo": "mortar", "l_so": "soil", "l_ru": "rust", "l_pp": "pink"}))
_c, _s, _pi = math.cos, math.sin, math.pi
L_RUST = {"stain": "hstain", "rust": "hrust"}
circ = lambda cu, cv, r, n=32, a0=0.0: [(cu + r * _c(a0 + 2 * _pi * k / n), cv + r * _s(a0 + 2 * _pi * k / n)) for k in range(n)]


# ------------------------------------------------------------------------------ small tools
# K is H with its round things cut to what their size needs: a 1 cm wire gets 5 sides, a drum 20.
K = _types.SimpleNamespace(**vars(H))
_n = lambda r, n: min(n, 4 if r < 0.0062 else 5 if r < 0.0125 else 6 if r < 0.019 else 8 if r < 0.035 else 10 if r < 0.06 else 12 if r < 0.1 else 16 if r < 0.2 else 20)
K.sweep_tube = lambda base, path, r, mk, sides=10, closed=False, r1=None: H.sweep_tube(base, path, r, mk, _n(max(r, r1 or 0), sides), closed, r1)
K.tb = lambda base, a, b, r, mk, n=10, r1=None: H.tb(base, a, b, r, mk, _n(max(r, r1 or 0), n), r1)
K.revolve = lambda base, prof, o, axis, mk, sides=24, deform=None, sharp=40.0: H.revolve(base, prof, o, axis, mk, _n(max(q[1] for q in prof), sides) if deform is None else sides, deform, sharp)
K.hoop = lambda base, loop, o, axis, mk, sides=36: H.hoop(base, loop, o, axis, mk, _n(max(q[1] for q in loop), sides))
K.ball3 = lambda base, c, r, mk, sides=18, rings=8, ribs=0, rib=0.1: H.ball3(base, c, r, mk, sides if ribs else _n(r, sides), ribs=ribs, rib=rib, rings=min(rings, 5))
K.smooth_path = lambda P, k=5: H.smooth_path(P, min(k, 2))


def _letters(base, s, size, place, depth, mk, bold=0.0):
    o = H.text_mesh(base, s, size, place, depth, mk, bold, res=1)
    q = Vector(H.ns["P"](place(0, 0, 0))) - Vector(H.ns["P"](place(0, 0, 1)))
    bm = bmesh.new()        # no back (H.noback reads normals through b2g, which adds the building's origin)
    bm.from_mesh(o.data)
    bm.normal_update()
    d = Vector((q.x, -q.z, q.y)).normalized()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.dot(d) > 0.9], context="FACES")
    bm.to_mesh(o.data)
    bm.free()
    return o


K.text_mesh = _letters


def cull_hidden(walls, floors):
    """Drops hand-made faces nobody can see: backs lying on a wall, undersides lying on a floor."""
    n = 0
    for o in bpy.data.objects:
        if o.type != "MESH" or "hand" not in o.keys() and not o.name.startswith(("Architrave", "FloorPlate")) or o.name.startswith(("TubBody", "Torn", "HangRoof")):
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.normal_update()
        dead = []
        for f in bm.faces:
            v = Vector((f.normal.x, f.normal.z, -f.normal.y))
            P = [b2g(q.co) for q in f.verts]
            if v.y < -0.98:
                if any(all(-0.03 < p.y - y < 0.03 for p in P) for y in floors):
                    dead.append(f)
            else:
                for (W, a0, a1, y0, y1) in walls:
                    k, a = (2, 0) if W.axis == "x" else (0, 2)
                    if v[k] * W.out < -0.98 and all(-0.012 < (p[k] - W.plane) * W.out < 0.026 and a0 - 0.1 < p[a] < a1 + 0.1 and y0 < p.y < y1 for p in P):
                        dead.append(f)
                        break
        if dead:
            n += len(dead)
            bmesh.ops.delete(bm, geom=dead, context="FACES")
            bm.to_mesh(o.data)
        bm.free()
    print("CULLED", n)


def _chamfer_box(base, x0, x1, y0, y1, z0, z1, r, mk):
    """A box with its edges broken (44 triangles)."""
    if r < 0.0045:
        return H.bx(base, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), ((x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2), mk)
    r = min(r, (x1 - x0) * 0.45, (y1 - y0) * 0.45, (z1 - z0) * 0.45)
    L, H_ = (x0, y0, z0), (x1, y1, z1)
    pts = []
    for q in range(8):
        c = [(L, H_)[q >> i & 1][i] for i in range(3)]
        s = [1 if not q >> i & 1 else -1 for i in range(3)]
        pts += [tuple(c[i] + (0 if i == k else s[i] * r) for i in range(3)) for k in range(3)]
    return H.ns["_hull"](base, [H.ns["P"](v) for v in pts], mk, False)


K.rb = _chamfer_box


def run(base, W, a0, a1, prof, mk, m0=0, m1=0, joints=1, gap=0.003):
    """A moulding along face W: prof [(d, y)] as a closed outline; m 1 / -1 miters that end round an
    outer / inner corner, 0 cuts it square. joints: in so many lengths."""
    out = []
    for i in range(joints):
        u, v = a0 + (a1 - a0) * i / joints, a0 + (a1 - a0) * (i + 1) / joints - (gap if i < joints - 1 else 0.0)
        e0, e1 = (m0 if i == 0 else 0), (m1 if i == joints - 1 else 0)
        rings = [[W.P(u - d * e0, y, d) for (d, y) in prof], [W.P(v + d * e1, y, d) for (d, y) in prof]]
        o = K.loft_rings(base, rings, mk, sharp=32)
        shut = [[Vector(g2b(p)) for p in q] for q, e in zip(rings, (i > 0 or m0, i < joints - 1 or m1)) if e]
        if shut:        # no end cap where two lengths or two mitres meet
            bm = bmesh.new()
            bm.from_mesh(o.data)
            dead = [f for f in bm.faces if any(all(any((v.co - p).length < 0.0005 for p in q) for v in f.verts) for q in shut)]
            bmesh.ops.delete(bm, geom=dead, context="FACES")
            bm.to_mesh(o.data)
            bm.free()
        out.append(o)
    return out


def lump(B, place, u0, u1, v0, v1, w, b, mk, w0=0.0, sides=(0, 1, 2, 3)):
    """One tile: a face w proud and sloping edges down to w0."""
    U = [Vector(place(*p)) for p in ((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1))]
    flip = (U[1] - U[0]).cross(U[2] - U[0]).dot(U[3] - U[0]) < 0
    b = min(b, (u1 - u0) * 0.3, (v1 - v0) * 0.3)
    q = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    t = [(u0 + b, v0 + b), (u1 - b, v0 + b), (u1 - b, v1 - b), (u0 + b, v1 - b)]
    lo, hi = [B.bm.verts.new(g2b(place(u, v, w0))) for (u, v) in q], [B.bm.verts.new(g2b(place(u, v, w))) for (u, v) in t]
    k = B.k(mk)
    for f in [hi] + [[lo[i], lo[(i + 1) % 4], hi[(i + 1) % 4], hi[i]] for i in sides]:
        B.bm.faces.new(f[::-1] if flip else f).material_index = k


def tiles(base, W, a0, a1, y0, y1, pw, ph, holes, pick, seed, w=0.016, b=0.007, g=0.007, gone=None, bond=0.0, chip=0.02, d0=0.0, full=False):
    """Glazed tiles (or blocks, bond 0.5) on face W. pick(a, y, r) -> paint key or None (no tile)."""
    r = rnd(seed)
    na, ny = max(1, round((a1 - a0) / pw)), max(1, round((y1 - y0) / ph))
    pw, ph = (a1 - a0) / na, (y1 - y0) / ny
    B = Batch(base)
    for j in range(ny):
        off = bond * pw if j % 2 else 0.0
        for i in range(na + (1 if off else 0)):
            A0, A1 = max(a0, a0 + pw * i - off), min(a1, a0 + pw * (i + 1) - off)
            Y0, Y1 = y0 + ph * j, y0 + ph * (j + 1)
            c, ch = ((A0 + A1) / 2, (Y0 + Y1) / 2), r.random()
            if A1 - A0 < 0.02 or (gone and gone(*c)):
                continue
            mk = pick(c[0], c[1], r)
            if mk is None:
                continue
            for (x0, x1, v0, v1) in rect_minus(A0 + g / 2, A1 - g / 2, Y0 + g / 2, Y1 - g / 2, holes):
                if x1 - x0 < 0.025 or v1 - v0 < 0.025:
                    continue
                if ch < chip and x1 - x0 > 0.1 and v1 - v0 > 0.1:      # a corner broken off
                    q, s = r.uniform(0.3, 0.6) * min(x1 - x0, v1 - v0), r.choice((0, 1, 2, 3))
                    P_ = [(x0, v0), (x1, v0), (x1, v1), (x0, v1)]
                    p, n, m = P_[s], P_[(s + 1) % 4], P_[s - 1]
                    cut = [tuple(Vector(p) + (Vector(m) - Vector(p)).normalized() * q), tuple(Vector(p) + (Vector(n) - Vector(p)).normalized() * q * 0.7)]
                    B.plate(W.P, P_[:s] + cut + P_[s + 1:], d0, d0 + w, mk, 0.005)
                else:       # in the field its upper edge is enough; all four beside a gap
                    edge = gone and (gone(c[0] - pw, c[1]) or gone(c[0] + pw, c[1]) or gone(c[0], c[1] - ph) or gone(c[0], c[1] + ph))
                    lump(B, W.P, x0, x1, v0, v1, d0 + w, b, mk, d0, (0, 1, 2, 3) if edge or full else ((2,) if W.out else ()))
    return B.done()


def peel(o, keys, seed, level, under="l_gw", k=(1.1, 7.0), axis="x", L=0.06):
    """Paint gone off wood in patches that run with the boards."""
    if o is None:
        return
    K.densify(o, 0.5)
    ka, ky = k

    def f(p, n=None):
        a = p[0] if axis == "x" else p[2]
        return H.N3((a * ka + seed, p[1] * ky, seed * 0.7), 1.0, 3) + 0.45 * H.N3((a * ka * 4, p[1] * ky * 2.5, seed), 1.0, 9) - level
    K.fine(o, f, L, 0.04)
    K.paint_rules(o, [(under, f, list(keys))])


def clapboard(W, a0, a1, y0, y1, holes, seed, pick, ex=0.152, gone=None, rag=(), m=(0, 0)):
    """Lapped boards on face W in random lengths; some cracked, slipped or gone. rag: wall ends
    (a, side) where the wall is torn off: the boards end there in splinters."""
    r = rnd(seed)
    good, bad = Batch("Clapboard"), Batch("ClapboardWorn")
    n = round((y1 - y0) / ex)
    ex = (y1 - y0) / n
    for j in range(n):
        Y = y0 + ex * j
        cuts, u = [a0], a0 + r.uniform(0.7, 3.2)
        while u < a1 - 0.6:
            cuts.append(u)
            u += r.uniform(1.7, 3.6)
        cuts.append(a1)
        for (c0, c1) in zip(cuts, cuts[1:]):
            mk, worn, lost = pick(r), r.random() < 0.13, r.random() < 0.016
            slip = r.uniform(-0.05, 0.05) if r.random() < 0.035 else 0.0
            for (x0, x1, v0, v1) in rect_minus(c0 + 0.0015, c1 - 0.0015, Y, Y + ex, holes):
                if lost or x1 - x0 < 0.04 or v1 - v0 < ex * 0.3 or (gone and gone((x0 + x1) / 2, Y)):
                    continue
                for (ra, s, yt) in rag:
                    if yt - 0.05 < Y and s > 0 and abs(x1 - ra) < 0.01:
                        x1 += r.uniform(-0.3, 0.0)
                    elif yt - 0.05 < Y and s < 0 and abs(x0 - ra) < 0.01:
                        x0 -= r.uniform(-0.3, 0.0)
                if slip:
                    x0, x1 = x0 + 0.007, x1 - 0.007
                x1, x0 = max(x1, x0 + 0.05), x0
                B = bad if worn else good
                k = B.k(mk)
                full = v0 < Y + 0.001
                prof = [(0.0, v0), (0.025 if full else 0.018, v0), (0.029 if full else 0.02, v0 + 0.006), (0.013 + 0.012 * (1 - min(1, (v1 - Y) / ex)), v1), (0.0, v1)]
                ym = (x0 + x1) / 2
                ring = []
                for (x, e) in ((x0, 0), (x1, 1)):
                    dy = slip * (x - ym) / max(0.5, x1 - x0) * 2
                    jag = r.uniform(-0.05, 0.05) if any(abs(x - q[0]) < 0.35 and q[2] - 0.05 < Y for q in rag) else 0.0
                    mit = (m[e] if x < a0 + 0.01 or x > a1 - 0.01 else 0) * (1 if e else -1)
                    ring.append([B.bm.verts.new(g2b(W.P(x + jag * (i in (1, 2)) + mit * d, y + dy, d + (0.006 if slip else 0.0)))) for i, (d, y) in enumerate(prof)])
                F = [[ring[0][i], ring[1][i], ring[1][i + 1], ring[0][i + 1]] for i in range(3 if not slip else 4)]
                if slip and x0 > a0 + 0.01 or x0 > c0 + 0.01 or any(abs(x0 - q[0]) < 0.35 for q in rag):
                    F.append(ring[0])
                if slip and x1 < a1 - 0.01 or x1 < c1 - 0.01 or any(abs(x1 - q[0]) < 0.35 for q in rag):
                    F.append(ring[1][::-1])
                fs = [B.bm.faces.new(q) for q in F]
                for q in fs:
                    q.material_index = k
                    q.normal_update()
                want = Vector(g2b(W.P(0, 0, 1))) - Vector(g2b(W.P(0, 0, 0)))
                if fs[1].normal.dot(want) < 0 and fs[2].normal.dot(want) < 0:
                    for q in fs:
                        q.normal_flip()
    good.done()
    o = bad.done()
    peel(o, [x for x in bad.keys], seed, 0.24, axis=W.axis, L=0.45)


def wood(o, mk, seed, level=0.3, axis="x", under="l_gw"):
    peel(o, [mk], seed, level, under, (1.6, 5.0), axis, 0.5)


# ------------------------------------------------------------------------------ window and door trim
_plain_sill_lintel = sill_lintel


def sill_lintel(W, a0, a1, y0, y1, mk=None, sill=True, lintel=True):
    """The casing round a window (detail.py's window makers call this): glazed navy tile on the
    ground floor, painted boards with a hood upstairs. All of it stands proud of the cladding."""
    seed = int(a0 * 37 + y0 * 11 + W.plane * 5 + (3 if W.axis == "x" else 0))
    if y0 < 3.0:
        tiles("CaseTile", W, a0 - 0.2, a0 - 0.072, y0 - 0.002, y1 + 0.002, 0.128, 0.2, [], lambda a, y, r: "l_nv", seed, w=0.034, b=0.01, full=True)
        tiles("CaseTile", W, a1 + 0.072, a1 + 0.2, y0 - 0.002, y1 + 0.002, 0.128, 0.2, [], lambda a, y, r: "l_nv", seed + 1, w=0.034, b=0.01, full=True)
        if lintel:
            B = Batch("CaseHead")       # a soldier course leaning out from a cream key
            B.plate(W.P, [(a0 - 0.184, y1 + 0.014), (a1 + 0.184, y1 + 0.014), (a1 + 0.184, y1 + 0.21), (a0 - 0.184, y1 + 0.21)], 0.0, 0.026, "l_gw", 0.0)      # its mortar bed
            n = 9
            for i in range(n):
                u, v = a0 - 0.2 + (a1 - a0 + 0.4) * i / n + 0.004, a0 - 0.2 + (a1 - a0 + 0.4) * (i + 1) / n - 0.004
                k = i == n // 2
                B.plate(W.P, [(u, y1 + 0.004), (v, y1 + 0.004), (v, y1 + (0.27 if k else 0.22)), (u, y1 + (0.27 if k else 0.22))], 0.0, 0.056 if k else 0.044, "l_wh" if k else "l_nv", 0.01)
            B.done()
            W.proud("lintel", a0 - 0.2, a1 + 0.2, y1 + 0.004, y1 + 0.22, 0.044)
        if sill:
            o = run("CaseSill", W, a0 - 0.22, a1 + 0.22, [(0.0, y0 - 0.13), (0.045, y0 - 0.13), (0.05, y0 - 0.1), (0.07, y0 - 0.09), (0.088, y0 - 0.075), (0.09, y0 - 0.055), (0.08, y0 - 0.04), (0.0, y0 - 0.004)], "l_wh")[0]
            K.rust_on(o, "l_wh", seed, 0.6, k=5.0, L=0.3, **L_RUST)
            W.proud("sill", a0 - 0.2, a1 + 0.2, y0 - 0.125, y0 - 0.03, 0.06)
        return
    B = Batch("Casing")
    for (u, v) in ((a0 - 0.148, a0 - 0.068), (a1 + 0.068, a1 + 0.148)):
        B.plate(W.P, [(u, y0 - 0.005), (v, y0 - 0.005), (v, y1 - 0.0005), (u, y1 - 0.0005)], 0.0, 0.041, "l_tw", 0.006)
    if lintel:
        B.plate(W.P, [(a0 - 0.148, y1), (a1 + 0.148, y1), (a1 + 0.148, y1 + 0.15), (a0 - 0.148, y1 + 0.15)], 0.0, 0.048, "l_tw", 0.006)
    if sill:
        B.plate(W.P, [(a0 - 0.14, y0 - 0.16), (a1 + 0.14, y0 - 0.16), (a1 + 0.14, y0 - 0.05), (a0 - 0.14, y0 - 0.05)], 0.0, 0.041, "l_tw", 0.006)
    wood(B.done(), "l_tw", seed, 0.34, W.axis)
    if lintel:
        o = run("CasingHood", W, a0 - 0.1555, a1 + 0.1555, [(0.0, y1 + 0.146), (0.056, y1 + 0.146), (0.062, y1 + 0.165), (0.085, y1 + 0.18), (0.095, y1 + 0.195), (0.095, y1 + 0.205), (0.0, y1 + 0.245)], "l_tw")[0]
        wood(o, "l_tw", seed + 2, 0.3, W.axis)
        W.proud("lintel", a0 - 0.148, a1 + 0.148, y1, y1 + 0.15, 0.045)
    if sill:
        o = run("CasingSill", W, a0 - 0.1488, a1 + 0.1488, [(0.0, y0 - 0.06), (0.08, y0 - 0.06), (0.088, y0 - 0.05), (0.088, y0 - 0.032), (0.08, y0 - 0.024), (0.0, y0 - 0.002)], "l_tw")[0]
        wood(o, "l_tw", seed + 3, 0.28, W.axis)
        W.proud("sill", a0 - 0.145, a1 + 0.145, y0 - 0.055, y0 - 0.03, 0.08)


def trim_hole(a0, a1, y0, y1):
    """What the cladding leaves free for that casing."""
    return (a0 - 0.205, a1 + 0.205, y0 - 0.137, y1 + 0.225) if y0 < 3.0 else (a0 - 0.141, a1 + 0.141, y0 - 0.157, y1 + 0.165)


def door_trim(W, a0, a1, h, y=0.0, mk="l_tw", head=0.13):
    """Mouldings on a plain doorway's boards: a back band, plinth blocks, corner blocks with a disc."""
    for (u, s) in ((a0, -1), (a1, 1)):
        for v, w in ((0.1, 0.012),):
            K.sweep_tube("DoorBand", [W.P(u + s * v, y + 0.2, 0.034), W.P(u + s * v, y + h, 0.034)], w, mk, 8)
            K.sweep_tube("DoorBand", [W.P(u + s * 0.018, y + 0.2, 0.032), W.P(u + s * 0.018, y + h, 0.032)], 0.008, mk, 8)
        B = Batch("DoorBlock")
        u0, u1 = sorted((u - s * 0.0, u + s * 0.125))
        B.plate(W.P, [(u0, y + 0.004), (u1, y + 0.004), (u1, y + 0.2), (u0, y + 0.2)], 0.0, 0.048, mk, 0.008)
        B.plate(W.P, [(u0, y + h), (u1, y + h), (u1, y + h + head), (u0, y + h + head)], 0.0, 0.056, mk, 0.008)
        B.done()
        c = W.P((u0 + u1) / 2, y + h + head / 2, 0.055)
        sg = W.out
        K.revolve("DoorRosette", [(0.0, 0.045), (0.011 * sg, 0.038), (0.005 * sg, 0.028), (0.015 * sg, 0.01), (0.016 * sg, 0.0)], c, "z" if W.axis == "x" else "x", mk, 14)
    K.sweep_tube("DoorBand", [W.P(a0, y + h + head - 0.016, 0.044), W.P(a1, y + h + head - 0.016, 0.044)], 0.012, mk, 8)


# ------------------------------------------------------------------------------ the outside
BUBBLES = {     # the bubbles laid in the tile: (a, y, radius) on each face
    ("x", -1): ((0.76, 0.98, 0.4), (2.95, 0.72, 0.3), (3.1, 2.2, 0.2), (6.15, 0.75, 0.34), (8.34, 1.45, 0.3), (8.3, 2.75, 0.22)),
    ("x", 1): ((3.75, 0.85, 0.5), (4.75, 1.95, 0.7), (6.25, 1.1, 0.42), (6.6, 2.5, 0.5), (3.6, 2.75, 0.3)),
    ("z", -1): ((0.8, 1.2, 0.62), (1.0, 2.75, 0.35), (6.6, 0.95, 0.52), (7.75, 2.1, 0.8), (9.3, 1.1, 0.45), (9.75, 2.6, 0.55), (6.35, 2.65, 0.3), (10.5, 1.7, 0.25)),
    ("z", 1): ((0.75, 1.0, 0.5), (1.0, 2.6, 0.4), (4.0, 1.4, 0.45), (4.05, 2.9, 0.25), (7.1, 1.1, 0.55), (10.3, 0.95, 0.45)),
}


def field_paint(a, y, r):
    q = r.random()
    return "l_sky" if q < 0.9 else ("l_sky3" if q < 0.925 else "l_sky2")


def _quad_tile(B, place, q, w, mk, b=0.006, flat=False, rim=True):
    """A four-cornered tile with sloping edges (flat: only its face and its outer and inner edge)."""
    if sum(a[0] * c[1] - c[0] * a[1] for a, c in zip(q, q[1:] + q[:1])) < 0:
        q = q[::-1]
    m = Vector((sum(p[0] for p in q) / 4, sum(p[1] for p in q) / 4))
    t = []
    for p in q:
        d = m - Vector(p)
        t.append(tuple(p) if flat else tuple(Vector(p) + d * min(0.3, b * 1.4 / max(d.length, 1e-4))))
    U = [Vector(place(*p)) for p in ((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1))]
    flip = (U[1] - U[0]).cross(U[2] - U[0]).dot(U[3] - U[0]) < 0
    lo, hi = [B.bm.verts.new(g2b(place(u, v, 0.0))) for (u, v) in q], [B.bm.verts.new(g2b(place(u, v, w))) for (u, v) in t]
    k = B.k(mk)
    for f in [hi] + [[lo[i], lo[(i + 1) % 4], hi[(i + 1) % 4], hi[i]] for i in (() if not rim else (1,) if flat else range(4))]:
        B.bm.faces.new(f[::-1] if flip else f).material_index = k


def bubbles_in(W, gone, holes):
    """The soap bubbles: a ring of curved white tiles round a pale disc, a shine at its top."""
    sx = SIDE[(W.axis, W.out)]
    B = Batch("BubbleTile")
    for (ca, cy, R) in BUBBLES[(W.axis, W.out)]:
        n = max(12, round(2 * _pi * R / 0.4))
        ok = lambda a, y: not gone(a, y) and not any(q[0] < a < q[1] and q[2] < y < q[3] for q in holes)
        whole = all(ok(ca + R * f * _c(_pi * k / 6), cy + R * f * _s(_pi * k / 6)) for k in range(12) for f in (0.4, 0.8))
        if whole:
            B.face([W.P(u, v, 0.0235) for (u, v) in circ(ca, cy, R - 0.081, 2 * n)], "l_sky2", tuple(Vector(W.P(0, 0, 1)) - Vector(W.P(0, 0, 0))))
        for i in range(n):
            t0, t1 = 2 * _pi * i / n, 2 * _pi * (i + 1) / n
            tm = (t0 + t1) / 2
            g = 0.004 / R
            if ok(ca + R * _c(tm), cy + R * _s(tm)):        # two facets a tile, so the ring reads round
                for (u, v) in ((t0 + g, tm), (tm, t1 - g)):
                    _quad_tile(B, W.P, [(ca + r * _c(q), cy + r * _s(q)) for (r, q) in ((R - 0.075, u), (R, u), (R, v), (R - 0.075, v))], 0.0275, "l_wh", flat=True)
            if not whole and ok(ca + R * 0.6 * _c(tm), cy + R * 0.6 * _s(tm)):
                _quad_tile(B, W.P, [(ca + r * _c(q), cy + r * _s(q)) for (r, q) in ((0.004, t0), (R - 0.081, t0), (R - 0.081, t1), (0.004, t1))], 0.0235, "l_sky2", flat=True, rim=False)
        if ok(ca + sx * R * 0.4, cy + R * 0.4):
            for (t0, t1) in ((0.45, 0.95), (1.1, 1.28)):
                k = 3
                P_ = [(ca + sx * r * _c(t0 + (t1 - t0) * i / k), cy + r * _s(t0 + (t1 - t0) * i / k)) for r, I in ((R * 0.5, range(k + 1)), (R * 0.66, range(k, -1, -1))) for i in I]
                k and B.plate(W.P, P_, 0.0235, 0.0345, "l_tw", 0.0)
    B.done()


SIDE = {("x", -1): -1, ("x", 1): 1, ("z", -1): 1, ("z", 1): -1}      # which way a reader's right runs along a face


def say(W, text, a, y, size, d, mk, bold=0.01, depth=0.0085):
    s = SIDE[(W.axis, W.out)]
    return K.text_mesh("Letters", text, size, lambda u, v, w: W.P(a + s * u, y + v, d + w), depth, mk, bold=bold)


def lost(W, seed, rag=(), k=0.8, level=0.44, keep=None):
    """Where the cladding has come away: patches, and raggedly round a blown hole."""
    def f(a, y):
        if keep and keep[0] < a < keep[1] and keep[2] < y < keep[3]:
            return False
        q = H.N3((a, y, seed), k, 1) + 0.3 * H.N3((a, y, seed), k * 4, 2)
        return q > level or any(u - 0.1 - 0.12 * q < a < v + 0.1 + 0.12 * q and p - 0.1 < y < t + 0.1 for (u, v, p, t) in rag)
    return f


CROWN = [(0.0, 8.0), (0.034, 8.0), (0.034, 8.2), (0.05, 8.215), (0.056, 8.25), (0.095, 8.28), (0.106, 8.318), (0.145, 8.345), (0.158, 8.388), (0.17, 8.39), (0.17, 8.44), (0.0, 8.46)]
BELT = [(0.0, 3.845), (0.032, 3.845), (0.034, 3.905), (0.058, 3.935), (0.084, 3.955), (0.084, 3.998), (0.034, 4.05), (0.034, 4.115), (0.0, 4.12)]


def facade(W, a0, a1, low, high, rag, corner, sk="tile"):
    """One side: low / high the holes in either storey's cladding, rag the blown holes' broken
    brick, corner = (0 left end, 1 right end) torn off upstairs or None."""
    seed = {("x", -1): 11, ("x", 1): 12, ("z", -1): 13, ("z", 1): 14}[(W.axis, W.out)]
    c = 0.0155 if W.axis == "x" else 0.0      # the walls along x own the corners
    gone = lost(W, seed, rag, keep={11: (0.3, 1.0, 1.4, 2.4), 13: (5.9, 6.7, 1.6, 2.3), 14: (7.9, 9.8, 1.6, 3.2)}.get(seed))      # whole tile under the bills and the painted words
    u0, u1 = a0 - c, a1 + c
    if sk == "tile":
        tiles("FootTile", W, a0 - (0.03 if c else 0), a1 + (0.03 if c else 0), 0.006, 0.32, 0.45, 0.32, low, lambda a, y, r: "l_nv" if r.random() < 0.9 else "l_nv2", seed, w=0.032, b=0.012, gone=lost(W, seed + 4, rag, level=0.6), chip=0.06)
        tiles("ListTile", W, u0, u1, 0.32, 0.4, 0.45, 0.08, low, lambda a, y, r: "l_wh", seed + 1, gone=gone)
        tiles("WallTile", W, u0, u1, 0.4, 3.4, 0.333, 0.333, low, field_paint, seed + 2, gone=gone)
        bubbles_in(W, gone, low)
        tiles("ListTile", W, u0, u1, 3.4, 3.48, 0.45, 0.08, low, lambda a, y, r: "l_nv", seed + 3, gone=gone)
        tiles("WallTile", W, u0, u1, 3.48, 3.85, 0.3, 0.37, low, lambda a, y, r: "l_wh" if r.random() < 0.85 else "l_cr", seed + 4, gone=gone)
    elif sk == "washboard":
        for (x0, x1, v0, v1) in rect_minus(u0, u1, 0.3, 3.85, low):
            n = max(2, int((x1 - x0) / 0.02))
            rg = [[W.P(x0 + (x1 - x0) * i / n, y, 0.03 + 0.014 * _s((x0 + (x1 - x0) * i / n) * 52)) for i in range(n + 1)] for y in (v0, v1)]
            K.obj_from("Corr", K.skin(rg, closed=False), ["l_sl"])
        run("Foot", W, u0, u1, [(0, 0.006), (0.05, 0.006), (0.05, 0.28), (0.0, 0.3)], "l_rdk")
    else:
        for (x0, x1, v0, v1) in rect_minus(u0, u1, 0.006, 3.85, low):
            n = max(1, round((x1 - x0) / 0.8))
            B = Batch("Pan")
            for i in range(n):
                p, q = x0 + (x1 - x0) * i / n + 0.004, x0 + (x1 - x0) * (i + 1) / n - 0.004
                B.plate(W.P, [(p, v0), (q, v0), (q, v1), (p, v1)], 0, 0.02, "l_nv", 0.005)
                if q - p > 0.3 and v1 - v0 > 0.5:
                    for (yy, zz) in ((v0 + 0.1, v0 + (v1 - v0) * 0.36), (v0 + (v1 - v0) * 0.36 + 0.1, v1 - 0.1)):
                        B.plate(W.P, [(p + 0.09, yy), (q - 0.09, yy), (q - 0.09, zz), (p + 0.09, zz)], 0, 0.04, "l_nv", 0.02)
            B.done()
    hi = [(a0 - 1, a1 + 1, 0, 4.0)] + list(high)
    ends = []
    if corner is not None:
        e, steps = corner
        for (h0, h1, y0, _t) in steps:
            hi.append((h0, h1 + 0.5, y0, 9) if e else (h0 - 0.5, h1, y0, 9))
            ends.append((h0 if e else h1, 1 if e else -1, y0))
    keep = (4.12 if sk == "tile" else 4.12)
    if sk in ("tile",):
        clapboard(W, a0, a1, keep, 8.0, hi, seed + 20, lambda r: r.choices(("l_ye", "l_ye2", "l_ye3"), (0.86, 0.12, 0.02))[0], gone=None, rag=ends, m=(0, 0))
    t0 = corner is not None and corner[0] == 0
    t1 = corner is not None and corner[0] == 1
    c0, c1 = (a0 if not t0 else max(q[0] for q in ends) + 0.02), (a1 if not t1 else min(q[0] for q in ends) - 0.02)
    for o in run("Belt", W, a0, a1, BELT, "l_tw", 1, 1, joints=3):
        wood(o, "l_tw", seed + 30, 0.42, W.axis)
    for o in run("Crown", W, c0, c1, CROWN, "l_tw", 0 if t0 else 1, 0 if t1 else 1, joints=3):
        wood(o, "l_tw", seed + 31, 0.42, W.axis)
    coping(W, c0, c1, 0 if t0 else 1, 0 if t1 else 1, seed)
    n = round((c1 - c0 - 0.5) / 1.15)
    for i in range(n + 1):        # brackets under the crown
        a = c0 + 0.25 + (c1 - c0 - 0.5) * i / n
        S_ = [(0.03, 7.99), (0.055, 7.985), (0.066, 8.01), (0.058, 8.035), (0.05, 8.06), (0.056, 8.11), (0.085, 8.17), (0.12, 8.21), (0.15, 8.25), (0.15, 8.318), (0.03, 8.318)]
        K.slab("Bracket", S_, lambda d, y, w, a=a: W.P(a + w, y, d), -0.0365, 0.0365, "l_ye" if sk == "tile" else "l_tw")
    for (a, torn, s) in ((a0, t0, 1), (a1, t1, -1)):      # corner boards
        B = Batch("CornerBoard")
        x = sorted((a - s * (0.036 if W.axis == "x" else 0.0), a + s * 0.15))
        B.plate(W.P, [(x[0], 4.107), (x[1], 4.107), (x[1], 4.92 if torn else 8.02), (x[0], 4.97 if torn else 8.02)], 0.0, 0.0445, "l_tw", 0.006)
        wood(B.done(), "l_tw", seed + 40 + s, 0.34, W.axis)


def coping(W, a0, a1, m0, m1, seed):
    """Painted sheet steel rolled over the pent wall top."""
    a0, a1 = a0 + (0.0 if m0 else 0.009), a1 - (0.0 if m1 else 0.009)
    back = TOP - T * PENT_TAN
    up = 0.0155 if W.axis == "x" else 0.008
    prof = [(0.01, 8.452), (0.178, 8.428), (0.184, 8.42), (0.19, 8.43), (0.188, 8.45)]
    prof += [(0.004 + 0.184 * _c(q), 8.45 + (TOP - 8.45 + up) * _s(q) ** 1.2) for q in [_pi / 2 * k / 7 for k in range(1, 8)]]
    prof += [(-T - 0.012, back + up + 0.002), (-T - 0.012, back - 0.07), (0.01, TOP - 0.07)]
    for i, o in enumerate(run("Coping", W, a0, a1, prof, "l_nv", m0, m1, joints=3)):
        K.rust_on(o, "l_nv", seed + i, 0.6, k=2.4, L=0.8, **L_RUST)


def washboard(a, y0=0.36, y1=2.9, w=0.3):
    """A pilaster that is a giant washboard: a wooden frame round a ribbed zinc plate."""
    P = WF_F.P
    B = Batch("WashFrame")
    for (u, v) in ((a, a + 0.055), (a + w - 0.055, a + w)):
        B.plate(P, [(u, y0), (v, y0), (v, y1), (u, y1)], 0.0, 0.062, "l_ca", 0.01)
    for (p, q) in ((y0 + 0.16, y0 + 0.24), (y1 - 0.42, y1 - 0.34), (y1 - 0.09, y1 - 0.02)):
        B.plate(P, [(a + 0.05, p), (a + w - 0.05, p), (a + w - 0.05, q), (a + 0.05, q)], 0.0, 0.055, "l_ca", 0.008)
    B.plate(P, [(a + 0.042, y1 - 0.353), (a + w - 0.042, y1 - 0.353), (a + w - 0.042, y1 - 0.077), (a + 0.042, y1 - 0.077)], 0.0, 0.026, "l_cr", 0.004)
    wood(B.done(), "l_ca", int(a * 10), 0.3, "y", "l_gw")
    lo, hi = y0 + 0.235, y1 - 0.415
    n = round((hi - lo) / 0.066) * 4
    rg = [[P(u, lo + (hi - lo) * i / n, 0.036 + 0.011 * _s(2 * _pi * (i + 0.5) / 4)) for u in (a + 0.05, a + w - 0.05)] for i in range(n + 1)]
    o = K.obj_from("WashRibs", K.skin(rg, closed=False), ["l_sl"], 60)
    _face_out(o, WF_F)
    K.text_mesh("WashName", "SUDS", 0.058, lambda u, v, q: P(a + w / 2 - u, y1 - 0.215 + v, 0.0255 + q), 0.009, "l_nv", bold=0.006)


def _face_out(o, W):
    """Turns an open sheet's faces out of wall W."""
    want = Vector(g2b(W.P(0, 0, 1))) - Vector(g2b(W.P(0, 0, 0)))
    if sum(p.normal.dot(want) * p.area for p in o.data.polygons) < 0:
        o.data.flip_normals()


# ------------------------------------------------------------------------------ things on the outside walls
def lining(W, a0, a1, y0, y1, mk="l_tw"):
    """Boards lining an open window's reveal."""
    e = 0.012
    for (u0, u1, v0, v1) in ((a0 - 0.008, a0 + e, y0 - 0.0072, y1 + 0.0072), (a1 - e, a1 + 0.008, y0 - 0.0072, y1 + 0.0072), (a0 + e, a1 - e, y1 - e, y1 + 0.008), (a0 + e, a1 - e, y0 - 0.008, y0 + e)):
        W.box("Lining", u0, u1, v0, v1, -T - 0.0085, 0.028, mk)


def wall_ac(W, a, y, seed):
    """A window air conditioner on brackets, same body as before: a steel case, louvers, a rusty foot."""
    p, q = W.P(a - 0.36, y, 0.0), W.P(a + 0.36, y + 0.46, 0.52)
    with clutter("WindowAC", col=("fixed", (min(p[0], q[0]), max(p[0], q[0]), y, y + 0.46, min(p[2], q[2]), max(p[2], q[2]))), separate=False):
        o = K.loft_rings("ACCase", [[W.P(a + u, y + v, d) for (u, v) in K.rrect(-h, h, 0.23 - k, 0.23 + k, 0.035, 4)] for (d, h, k) in ((0.0, 0.36, 0.23), (0.47, 0.36, 0.23), (0.5, 0.345, 0.215), (0.5, 0.31, 0.18), (0.475, 0.31, 0.18))], "l_gw2")
        K.rust_on(o, "l_gw2", seed, 0.4, low=y, k=5.0, L=1.0, **L_RUST)
        B = Batch("ACLouver")
        for i in range(8):
            v = y + 0.062 + i * 0.043
            B.plate(lambda u, vv, w, v=v: W.P(a + u, v + vv, 0.478 + w + (0.018 - vv * 0.5)), [(-0.305, 0.0), (0.305, 0.0), (0.305, 0.026), (-0.305, 0.026)], 0.0, 0.006, "l_sd", 0.002)
        B.done()
    for s in (-0.29, 0.29):
        for (b, e) in (((0.03, -0.014), (0.46, -0.014)), ((0.04, -0.115), (0.4, -0.014)), ((0.04, -0.12), (0.04, 0.0))):
            K.tb("ACBracket", W.P(a + s, y + b[1], b[0]), W.P(a + s, y + e[1], e[0]), 0.013, "l_ru", 8)


def downspout(W, a, ytop, d=0.126):
    q = W.P
    K.loft_rings("Hopper", [[q(a + u, y, d + v) for (u, v) in K.rrect(-s * 1.4, s * 1.4, -s, s, 0.03, 4)] for (y, s) in ((ytop - 0.36, 0.045), (ytop - 0.26, 0.078), (ytop - 0.1, 0.08), (ytop - 0.08, 0.088), (ytop - 0.055, 0.088))], "l_tw")
    for (y0, y1) in ((ytop - 0.34, 4.6), (4.64, 0.22)):
        pts = [q(a, y0, d), q(a, y1, d)] if y1 > 1 else K.smooth_path([q(a, y0, d), q(a, 2.4, d), q(a, 0.45, d), q(a, 0.24, d + 0.04), q(a, 0.1, d + 0.16)], 4)
        o = K.sweep_tube("Pipe", pts, 0.047 if y1 > 1 else 0.052, "l_tw", 16)
        K.rust_on(o, "l_tw", int(a * 3 + y0), 0.5, k=3.0, L=1.0, **L_RUST)
    for y in (0.9, 2.9, 4.6, 6.3):
        K.tb("PipeStrap", q(a, y - 0.014, d), q(a, y + 0.014, d), 0.06, "l_gm", 10)
        W.box("PipeClip", a - 0.075, a + 0.075, y - 0.012, y + 0.012, 0.0, 0.068, "l_gm")


def sock(place, mk, s=1.0, toe="l_wh", th=0.016):
    """One sock, flat: the foot to +u; toe and cuff in their own color."""
    P_ = [(-0.045, 0.0), (0.045, 0.0), (0.045, -0.13), (0.06, -0.165), (0.14, -0.175), (0.165, -0.2), (0.16, -0.235), (0.13, -0.255), (0.02, -0.255), (-0.025, -0.24), (-0.048, -0.2)]
    f = lambda u, v, w: place(s * u, s * v, w)
    K.slab("Sock", P_, f, 0.0, th, mk)
    K.slab("SockBit", [(-0.056, -0.035), (-0.056, 0.008), (0.056, 0.008), (0.056, -0.035)], f, 0.0065, th + 0.007, toe)
    K.slab("SockBit", [(0.112, -0.162), (0.148, -0.1655), (0.18, -0.198), (0.1695, -0.243), (0.134, -0.264), (0.108, -0.264)], f, 0.0065, th + 0.007, toe)


def poster(W, a, y, w, h, lines, seed, d=0.0275, art=None, paper="l_pa", tilt=0.0):
    """A bill pasted on the wall, its top corner lifted; lines [(text, v, size, paint)]."""
    R_ = math.radians(tilt)
    s = SIDE[(W.axis, W.out)]
    F = lambda u, v, q: W.P(a + s * (u * _c(R_) - v * _s(R_)), y + u * _s(R_) + v * _c(R_), d + q)
    n = 8
    rows = [[F(-w / 2 + w * i / n, -h / 2 + h * j / n, 0.0075 + 0.08 * max(0.0, i / n + j / n - 1.6) ** 1.5) for i in range(n + 1)] for j in range(n + 1)]
    o = K.obj_from("Bill", K.skin(rows, closed=False), [paper], 70)
    _face_out(o, W)
    for (t, v, size, mk) in lines:
        K.text_mesh("BillText", t, size, lambda u, vv, q, v=v: F(u, v + vv, 0.007 + q), 0.0075, mk, bold=0.004)
    if art:
        art(F)


def outside_bits():
    """Posters, a painted line on the side street, dryer vents, meters, the entrance."""
    for (t, y, h, mk) in (("WASH", 2.75, 0.32, "l_wh"), ("DRY", 2.3, 0.32, "l_wh"), ("LOSE A SOCK", 1.95, 0.2, "l_nv")):
        say(WF_E, t, 8.85, y, h, 0.0155, mk, bold=0.02)
    poster(WF_F, 0.62, 1.95, 0.42, 0.58, (("MISSING", 0.21, 0.07, "l_rdk"), ("LEFT SOCK", -0.19, 0.05, "l_nv2")), 1, tilt=-3,
           art=lambda F: sock(lambda u, v, w: F(u - 0.05, v + 0.13, 0.0075 + w), "l_rd", 0.95, "l_wh", th=0.008))
    poster(WF_W, 6.3, 1.95, 0.5, 0.36, (("QUIT STARING", 0.08, 0.05, "l_nv2"), ("AT THE DRYER", 0.0, 0.05, "l_nv2"), ("- MGMT", -0.1, 0.04, "l_rdk")), 2, paper="l_ye2", tilt=4)
    for (x, y) in ((4.95, 2.95), (5.5, 2.95)):        # dryer vents: a hood over three flaps
        B = Batch("VentFlap")
        W = WF_B
        B.plate(W.P, K.rrect(x - 0.16, x + 0.16, y - 0.16, y + 0.16, 0.02, 2), 0.0, 0.036, "l_gw2", 0.006)
        for k in range(3):
            v = y + 0.02 - k * 0.07
            G = lambda p, q, w, v=v: W.P(p, v + q, 0.036 + w + 0.028 * (0.065 - q) / 0.065)
            B.plate(G, [(x - 0.115, 0.0), (x + 0.115, 0.0), (x + 0.115, 0.065), (x - 0.115, 0.065)], 0.0, 0.006, "l_gw2", 0.002)
        B.done()
        K.loft_rings("VentHood", [[W.P(x + e, yy, d) for (yy, d) in ((y + 0.095, 0.03), (y + 0.14, 0.03), (y + 0.11, 0.13), (y + 0.095, 0.135), (y + 0.085, 0.125))] for e in (-0.14, 0.14)], "l_gw2")
    K.rb("GasMeter", 5.0, 5.28, 0.42, 0.76, Z1 + 0.06, Z1 + 0.24, 0.04, "l_gw2")       # the gas meter, its pipe up into the wall
    K.revolve("GasDial", [(0.0, 0.085), (0.02, 0.085), (0.025, 0.07), (0.018, 0.0)], (5.14, 0.63, Z1 + 0.238), "z", "l_pa", 26)
    K.sweep_tube("GasPipe", K.smooth_path([(5.07, 0.75, Z1 + 0.15), (5.07, 0.95, Z1 + 0.15), (5.07, 1.1, Z1 + 0.12), (5.07, 1.15, Z1 - 0.02)], 4), 0.02, "l_ye3", 12)
    K.sweep_tube("GasPipe", K.smooth_path([(5.21, 0.75, Z1 + 0.15), (5.21, 0.9, Z1 + 0.15), (5.33, 0.95, Z1 + 0.15), (5.38, 0.8, Z1 + 0.15), (5.38, 0.4, Z1 + 0.15), (5.38, 0.0, Z1 + 0.15)], 4), 0.02, "l_ye3", 12)
    # the electric meter by the corner of the side street
    K.rb("MeterBox", X1 + 0.012, X1 + 0.13, 1.5, 1.9, 10.5, 10.78, 0.015, "l_st")
    K.revolve("MeterGlass", [(0.0, 0.1), (0.02, 0.1), (0.06, 0.085), (0.085, 0.05), (0.09, 0.0)], (X1 + 0.128, 1.74, 10.64), "x", "l_ch", 28)
    K.sweep_tube("Conduit", [(X1 + 0.07, 1.89, 10.64), (X1 + 0.07, 3.86, 10.64)], 0.02, "l_st", 12)
    K.sweep_tube("Conduit", [(X1 + 0.06, 1.51, 10.64), (X1 + 0.06, 0.0, 10.64)], 0.018, "l_st", 12)
    # the entrance: a step with a brass nosing and a worn mat; a bulkhead lamp over the door
    K.rb("StepStone", 3.55, 5.45, -0.01, 0.06, -0.6, 0.02, 0.014, "l_cn")
    K.sweep_tube("StepNose", [(3.6, 0.057, -0.572), (5.4, 0.057, -0.572)], 0.012, "l_br", 8)
    B = Batch("DoorMat")
    for i in range(13):
        B.plate(lambda u, v, w: (u, 0.054 + w, v), [(4.0 + i * 0.078, -0.5), (4.066 + i * 0.078, -0.5), (4.066 + i * 0.078, -0.14), (4.0 + i * 0.078, -0.14)], 0.0, 0.016, "l_rb" if i % 3 else "l_rdk", 0.004)
    B.done()
    y = DOOR_LAMP[1]
    K.revolve("DoorLampBase", [(0.0, 0.0), (0.0, 0.095), (-0.03, 0.095), (-0.04, 0.085), (-0.04, 0.0)], (4.5, y, 0.0), "z", "l_gm", 28)
    K.revolve("DoorLampGlass", [(-0.035, 0.07), (-0.07, 0.07), (-0.1, 0.055), (-0.118, 0.03), (-0.122, 0.0)], (4.5, y, 0.0), "z", "sec_light", 24)
    for t in (0.0, _pi / 2):
        K.sweep_tube("DoorLampCage", [(4.5 + 0.082 * _c(q) * _c(t), y + 0.082 * _c(q) * _s(t), -0.036 - 0.097 * _s(q)) for q in [_pi * k / 8 for k in range(9)]], 0.005, "l_gm", 6)
    K.hoop("DoorLampCage", [(-0.005, 0.078), (0.0, 0.084), (0.005, 0.078), (0.0, 0.072)], (4.5, y, -0.075), "z", "l_gm", 24)


DOOR_LAMP = (4.5, 2.655, -0.1)


def brick_edge(W, a0, a1, y, seed):
    """The broken top of the wall: whole and half bricks still in their mortar."""
    r = rnd(seed)
    B = Batch("EdgeBrick")
    u = a0 + 0.02
    while u < a1 - 0.06:
        L = r.choice((0.2, 0.2, 0.1))
        if r.random() < 0.8:
            h = r.uniform(0.035, 0.07)
            for (d0, d1) in ((-0.135, -0.013), (-0.288, -0.165)):
                if r.random() < 0.85:
                    p, q = W.P(u, y, d0), W.P(min(a1 - 0.009, u + L), y + h, d1)
                    B.plate(lambda u_, v_, w_: (u_, y + 0.0005 + w_, v_), [(min(p[0], q[0]), min(p[2], q[2])), (max(p[0], q[0]), min(p[2], q[2])), (max(p[0], q[0]), max(p[2], q[2])), (min(p[0], q[0]), max(p[2], q[2]))], 0.0, h * r.uniform(0.6, 1.0), r.choice(("l_bi", "l_bi", "l_bd", "l_mo")), 0.009)
        u += L + 0.024
    B.done()


def torn_floor(x0, x1, z0, z1, y, seed, sides="nswe", top="l_wd", tar=False):
    """Round a hole through a wooden floor or roof: joists snapped off, boards splintered, plaster
    hanging under them."""
    r = rnd(seed)
    for (ax, e, u0, u1, s, nm) in (("x", z0, x0, x1, 1, "n"), ("x", z1, x0, x1, -1, "s"), ("z", x0, z0, z1, 1, "w"), ("z", x1, z0, z1, -1, "e")):
        if nm not in sides:
            continue
        pt = lambda u, v, d, ax=ax, e=e, s=s: (u, v, e + s * d) if ax == "x" else (e + s * d, v, u)
        u = u0 + 0.032
        while u < u1 - 0.06:          # boards
            w = min(r.uniform(0.11, 0.16), u1 - u - 0.008)
            L = r.uniform(0.03, 0.26)
            tip = r.uniform(-0.05, 0.0)
            P_ = [(u, -0.03), (u + w - 0.006, -0.03), (u + w - 0.006, L * r.uniform(0.5, 1.0)), (u + w * 0.6, L), (u + w * 0.35, L * r.uniform(0.55, 0.9)), (u, L * r.uniform(0.6, 1.0))]
            K.slab("TornBoard", P_, lambda a, d, q, tip=tip, L=L: pt(a, y - 0.028 + q + tip * max(0.0, d) / L, d), 0.0, 0.035, top if not tar else "l_gm")
            if r.random() < 0.6:
                K.slab("TornSub", [(u + 0.007, -0.022), (u + w - 0.01, -0.022), (u + w * 0.7, L * 0.55), (u + 0.007, L * 0.4)], lambda a, d, q: pt(a, y - 0.064 + q, d), 0.0, 0.02, "l_wlt")
            u += w
        n = max(2, round((u1 - u0) / 0.42))
        for i in range(n):          # joists
            a = u0 + (u1 - u0) * (i + 0.5) / n
            L = r.uniform(0.06, 0.3)
            S_ = [(-0.03, y - 0.066), (L * 0.6, y - 0.066), (L, y - 0.12), (L * 0.75, y - 0.17), (L * 0.95, y - 0.24), (-0.03, y - 0.25)]
            K.slab("TornJoist", S_, lambda d, v, w, a=a: pt(a + w, v, d), -0.028, 0.028, "l_wdk")
        u = u0 + 0.05
        while u < u1 - 0.15:          # the ceiling under it
            w = min(r.uniform(0.2, 0.5), u1 - u - 0.02)
            L, dr = r.uniform(0.04, 0.18), r.uniform(0.0, 0.12)
            K.slab("TornPlaster", [(u, -0.02), (u + w, -0.02), (u + w * 0.85, L * 0.8), (u + w * 0.45, L), (u + w * 0.1, L * 0.7)], lambda a, d, q, dr=dr, L=L: pt(a, y - 0.295 - q - dr * max(0.0, d) / L, d), -0.006, 0.02, "l_cr")
            u += w + r.uniform(0.05, 0.3)


def torn_corner():
    for (W, steps) in ((WF_F, CORNER_F), (WF_E, CORNER_E)):
        for (a0, a1, y0, _y1) in steps:
            brick_edge(W, max(a0, 0.3) if W is WF_E else a0, min(a1, X1), y0, 7551 + int(a0 * 7))
    x0, x1, z0, z1 = CORNER
    torn_floor(x0, x1, z0, z1, 8.0, 7555, sides="sw", tar=True)
    # a slab of roof still hanging by its felt
    with K.sub((7.65, 7.83, z1 - 0.02), pitch=-58):
        K.slab("HangRoof", [(-0.6, -0.02), (0.62, -0.02), (0.5, -0.5), (0.2, -0.72), (-0.1, -0.6), (-0.45, -0.66)], lambda u, v, w: (u, w, v), 0.03, 0.055, "l_gm")
        for k in range(5):
            K.rb("HangRoof", -0.55 + k * 0.225, -0.34 + k * 0.225, 0.0, 0.033, -0.4 - 0.06 * (k % 3), 0.0, 0.006, "l_wlt" if k % 2 else "l_wd")
    for (a, b, c) in (((6.95, 7.72, z1), (6.9, 7.45, z1 - 0.3), (7.0, 7.2, z1 - 0.34)), ((x0, 7.78, 1.2), (x0 + 0.3, 7.5, 1.25), (x0 + 0.33, 7.2, 1.15))):
        K.sweep_tube("LooseWire", K.smooth_path([a, b, c], 5), 0.008, "l_rb", 6)


# ------------------------------------------------------------------------------ room finishes
def skirt(W, a0, a1, y, holes, mk, h=0.12, d=0.02, base="Skirting"):
    for (x0, x1, v0, _v1) in rect_minus(a0, a1, y, y + h, holes):
        if x1 - x0 > 0.06 and v0 < y + 0.001:
            run(base, W, x0, x1, [(0.0, y), (d, y), (d, y + h - 0.03), (d * 0.7, y + h - 0.012), (d * 0.35, y + h), (0.0, y + h)], mk)


def rail(W, a0, a1, y, holes, mk, base="Rail", d=0.034):
    for (x0, x1, v0, _v1) in rect_minus(a0, a1, y - 0.03, y + 0.03, holes):
        if x1 - x0 > 0.06 and v0 < y - 0.029:
            run(base, W, x0, x1, [(0.0, y - 0.035), (0.016, y - 0.03), (0.02, y - 0.008), (d, y), (d, y + 0.016), (d - 0.008, y + 0.024), (0.0, y + 0.028)], mk)


def hall_wall(W, a0, a1, holes, seed, rag=(), low=()):
    """The wash hall: cream tile in running bond to 1.3 m under a navy cap, painted board above,
    three stripes running round the room. low: what stands in front of the tile."""
    near = lost(W, seed, rag, level=0.62)
    tiles("HallTile", W, a0, a1, 0.14, 1.3, 0.42, 0.145, list(holes) + list(low), lambda a, y, r: "l_cr" if r.random() < 0.88 else "l_wh", seed, w=0.012, b=0.005, g=0.006, gone=near, bond=0.5, chip=0.012)
    h2 = list(holes) + [(u - 0.18, v + 0.18, p, q) for (u, v, p, q) in rag]
    tiles("HallFoot", W, a0, a1, 0.018, 0.14, 0.6, 0.122, h2 + list(low), lambda a, y, r: "l_nv", seed + 1, w=0.018, b=0.008, g=0.005)
    rail(W, a0, a1, 1.33, h2 + [q for q in low if q[3] > 1.4], "l_nv", "HallCap")
    n = max(1, round((a1 - a0) / 1.2))
    B = Batch("HallBoard")
    for i in range(n):
        u, v = a0 + (a1 - a0) * i / n + 0.004, a0 + (a1 - a0) * (i + 1) / n - 0.004
        for (x0, x1, v0, v1) in rect_minus(u, v, 1.355, 3.66, list(holes) + [(p - 0.12 - 0.07 * ((i + k) % 3), q + 0.1 + 0.08 * ((i * k) % 3), m, t + 0.12) for k, (p, q, m, t) in enumerate(rag)]):
            if x1 - x0 > 0.04 and v1 - v0 > 0.04:
                B.plate(W.P, [(x0, v0), (x1, v0), (x1, v1), (x0, v1)], 0.0, 0.011, "l_sky2", 0.0)
    o = B.done()
    # damp coming down from the flats
    K.densify(o, 1.8)
    damp = lambda p, e=0.0: H.N3((p[0] * 0.9, 0.0, p[2] * 0.9 + seed), 1.0, 5) * 1.5 + 0.28 * H.N3(p, 3.0, seed) - (3.7 - p[1]) * 0.75 + 0.08 + e
    K.fine(o, damp, 0.75, 0.03)
    K.paint_rules(o, [("l_gw2", lambda p, n: damp(p, 0.12), ["l_sky2"]), ("l_cr", lambda p, n: damp(p), ["l_sky2", "l_gw2"])])
    B = Batch("Stripe")
    for (y, mk) in ((3.3, "l_or"), (3.18, "l_ye3"), (3.06, "l_nv")):
        for (x0, x1, _a, _b) in rect_minus(a0, a1, y, y + 0.1, [(p - 0.007, q + 0.007, m, t) for (p, q, m, t) in holes] + [(p - 0.307, q + 0.307, m, t + 0.307) for (p, q, m, t) in rag]):
            if x1 - x0 < 0.03 or _b - _a < 0.099:
                continue
            B.plate(W.P, [(x0, y), (x1, y), (x1, y + 0.1), (x0, y + 0.1)], 0.004, 0.0175, mk, 0.002)
    B.done()


def block_wall(W, a0, a1, y0, y1, holes, seed, rag=()):
    """Painted block: green to shoulder height, cream above."""
    tiles("Block", W, a0, a1, y0, y1, 0.6, 0.3, holes, lambda a, y, r: ("l_gn" if r.random() < 0.9 else "l_pt") if y < 1.4 else ("l_cr" if r.random() < 0.9 else "l_wh"),
          seed, w=0.012, b=0.009, g=0.004, gone=lost(W, seed, rag, level=0.72), bond=0.5, chip=0.0)


def bead_wall(W, a0, a1, y, holes, seed):
    tiles("Bead", W, a0, a1, y + 0.1, y + 0.9, 0.14, 0.8, holes, lambda a, q, r: "l_pt" if r.random() < 0.85 else "l_ptl", seed, w=0.014, b=0.006, g=0.002, chip=0.03, gone=lost(W, seed, level=0.75))
    skirt(W, a0, a1, y + 0.001, holes, "l_gn", 0.13, 0.022)
    rail(W, a0, a1, y + 0.925, holes, "l_gn", "BeadCap", 0.05)
    rail(W, a0, a1, y + 2.8, holes, "l_gn", "PictureRail", 0.03)
    # wide paper stripes up to the picture rail, plain board over it
    near = lost(W, seed, k=0.6, level=0.62)
    tiles("HallPaper", W, a0, a1, y + 0.955, y + 2.76, 0.3, 1.805, holes, lambda a, q, r: "l_cr" if int(a / 0.3) % 2 else "l_ye2", seed + 1, w=0.0075, b=0.0, g=0.0006, chip=0.0)
    tiles("HallFrieze", W, a0, a1, y + 2.83, y + 3.69, 1.2, 0.86, holes, lambda a, q, r: "l_cr", seed + 2, w=0.009, b=0.004, g=0.004, chip=0.0, gone=near)


def paper_wall(W, a0, a1, y0, y1, holes, seed):
    """Wallpaper hung in strips: rose stripes and a chain of cream diamonds; some strips let go at
    the top and roll forward, some are torn off over the plaster."""
    r = rnd(seed)
    n = max(1, round((a1 - a0) / 0.52))
    w = (a1 - a0) / n
    B = Batch("Wallpaper")
    D = 0.0075
    want = tuple(Vector(W.P(0, 0, 1)) - Vector(W.P(0, 0, 0)))
    P = lambda u, v: W.P(u, v, D)
    cols = [(0.0, 0.3, "l_tc"), (0.3, 0.36, "l_cr"), (0.36, 0.62, "dia"), (0.62, 0.68, "l_cr"), (0.68, 1.0, "l_tc")]
    for i in range(n):
        x, q = a0 + w * i, r.random()
        top = [y1] * 5
        if q < 0.2:
            m = y1 - r.uniform(0.3, 1.3)
            rolled = q < 0.13 and not any(h[0] - 0.1 < x + w and h[1] + 0.1 > x and h[2] - 0.4 < m < h[3] + 0.4 for h in holes)
            top = [m] * 5 if rolled else [m + r.uniform(-0.12, 0.12) for _ in range(5)]
            if rolled:
                R_ = r.uniform(0.035, 0.06)
                pr = [(D, m - 0.01), (D + 0.004, m + 0.01)] + [(D + 0.006 + R_ - R_ * _c(g) * (1 - g * 0.06), m + 0.012 + R_ * _s(g) * (1 - g * 0.06)) for g in [0.2 + 5.4 * k / 12 for k in range(13)]]
                o = K.obj_from("PaperRoll", K.skin([[W.P(xx, yy, d) for (d, yy) in pr] for xx in (x + 0.01, x + w - 0.01)], closed=False), ["l_pa"], 60)
                K.thicken(o, 0.003)
        for c, (f0, f1, mk) in enumerate(cols):
            u0, u1 = x + w * f0 + (0.002 if c == 0 else 0), x + w * f1 - (0.002 if c == 4 else 0)
            for (p, e, v0, v1) in rect_minus(u0, u1, y0, top[c], holes):
                if e - p < 0.004 or v1 - v0 < 0.02:
                    continue
                if mk != "dia" or e - p < 0.06:
                    B.face([P(p, v0), P(e, v0), P(e, v1), P(p, v1)], "l_rdk" if mk == "dia" else mk, want)
                    continue
                k = max(1, round((v1 - v0) / 0.54))
                for j in range(k):
                    b, t = v0 + (v1 - v0) * j / k, v0 + (v1 - v0) * (j + 1) / k
                    m, h = (p + e) / 2, (b + t) / 2
                    B.face([P(m, b), P(e, h), P(m, t), P(p, h)], "l_cr" if j % 2 else "l_ye2", want)
                    for tri in (((p, b), (m, b), (p, h)), ((m, b), (e, b), (e, h)), ((e, h), (e, t), (m, t)), ((p, h), (m, t), (p, t))):
                        B.face([P(*z) for z in tri], "l_rdk", want)
    B.done()
    skirt(W, a0, a1, 4.001, holes, "l_tw", 0.15, 0.024)
    rail(W, a0, a1, y1 + 0.02, holes, "l_tw", "Cove", 0.045)


def board_wall(W, a0, a1, y0, y1, holes, seed):
    """Varnished knotty boards, upright."""
    r = rnd(seed)
    tiles("KnottyBoard", W, a0, a1, y0, y1, 0.165, y1 - y0, holes, lambda a, y, q: q.choices(("l_ca", "l_wd", "l_co", "l_wlt"), (0.5, 0.22, 0.18, 0.1))[0], seed, w=0.017, b=0.008, g=0.003, chip=0.0, gone=lambda a, y: H.N3((a, seed, 0), 2.2, 3) > 0.62)
    B = Batch("Knot")
    for _ in range(int((a1 - a0) * 2.2)):
        s, y = r.uniform(0.014, 0.03), r.uniform(y0 + 0.2, y1 - 0.2)
        a = a0 + (math.floor(r.uniform(0.1, a1 - a0 - 0.2) / 0.165) + r.uniform(0.35, 0.65)) * 0.165
        if not any(h[0] - 0.06 < a < h[1] + 0.06 and h[2] - 0.06 < y < h[3] + 0.06 for h in holes) and H.N3((a, seed, 0), 2.2, 3) < 0.5:
            B.plate(W.P, [(a + s * 0.8 * _c(q), y + s * 1.5 * _s(q)) for q in [2 * _pi * k / 8 for k in range(7)]], 0.012, 0.0235, "l_wdk", 0.0)
    B.done()
    skirt(W, a0, a1, 4.001, holes, "l_wdk", 0.12, 0.028)
    rail(W, a0, a1, y1, holes, "l_wdk", "Cove", 0.04)


def drop_ceiling(x0, x1, z0, z1, y, hole, seed, lamps):
    """A hung ceiling: white pads in a steel grid, stained, some down or sagging; none over the hole."""
    r = rnd(seed)
    nx, nz = round((x1 - x0) / 0.6), round((z1 - z0) / 0.6)
    dx, dz = (x1 - x0) / nx, (z1 - z0) / nz
    B = Batch("CeilPad")
    F = lambda u, v, w: (u, y - w, v)
    boxes = [(lx - 0.685, lx + 0.685, lz - 0.145, lz + 0.145) for (lx, lz) in lamps]
    cut = lambda u0, u1, v0, v1: u1 > hole[0] - 0.12 and u0 < hole[1] + 0.12 and v1 > hole[2] - 0.12 and v0 < hole[3] + 0.12
    for i in range(nx):
        for j in range(nz):
            u, v = x0 + dx * i + 0.012, z0 + dz * j + 0.012
            u2, v2 = u + dx - 0.024, v + dz - 0.024
            q = r.random()
            if cut(u, u2, v, v2):
                continue
            mk = "l_tw" if q < 0.85 else "l_cr"
            if any(u < b[1] and u2 > b[0] and v < b[3] and v2 > b[2] for b in boxes):
                for (a0, a1, b0, b1) in rect_minus(u, u2, v, v2, boxes):
                    if a1 - a0 > 0.03 and b1 - b0 > 0.03:
                        lump(B, F, a0, a1, b0, b1, 0.012, 0.006, mk)
            elif q < 0.07:
                continue
            elif q < 0.11:       # one corner let go
                lump(B, lambda a, b, w, u=u, v=v: (a, y - w - 0.3 * ((b - v) / dz) * ((a - u) / dx + 0.3), b), u, u2, v, v2, 0.012, 0.006, "l_cr")
            else:
                lump(B, F, u, u2, v, v2, 0.012, 0.006, mk, 0.0, ())
    B.done()
    B = Batch("CeilGrid")
    for i in range(nx + 1):
        g = x0 + dx * i
        for (p, q) in (((z0, z1),) if not hole[0] - 0.1 < g < hole[1] + 0.1 else ((z0, hole[2] - 0.2), (hole[3] + 0.2, z1))):
            for (_a, _b, p1, q1) in rect_minus(g - 0.016, g + 0.016, p, q, [(b[0], b[1], b[2], b[3]) for b in boxes if b[0] < g < b[1]]):
                lump(B, F, g - 0.016, g + 0.016, p1, q1, 0.0205, 0.004, "l_sl")
    for j in range(nz + 1):
        g = z0 + dz * j
        for (p, q) in (((x0, x1),) if not hole[2] - 0.1 < g < hole[3] + 0.1 else ((x0, hole[0] - 0.2), (hole[1] + 0.2, x1))):
            for (p1, q1, _a, _b) in rect_minus(p, q, g - 0.016, g + 0.016, [b for b in boxes if b[2] < g < b[3]]):
                lump(B, F, p1, q1, g - 0.016, g + 0.016, 0.0265, 0.004, "l_sl")
    B.done()


def tin_ceiling(x0, x1, z0, z1, y):
    """Pressed tin: each sheet a raised frame, a step and a boss."""
    nx, nz = round((x1 - x0) / 0.62), round((z1 - z0) / 0.62)
    dx, dz = (x1 - x0) / nx, (z1 - z0) / nz
    B = Batch("Tin")
    F = lambda u, v, w: (u, y - w, v)
    for i in range(nx):
        for j in range(nz):
            u, v = x0 + dx * (i + 0.5), z0 + dz * (j + 0.5)
            mk = "l_cr" if (i * 7 + j * 3) % 11 else "l_gw2"
            lump(B, F, u - dx / 2 + 0.002, u + dx / 2 - 0.002, v - dz / 2 + 0.002, v + dz / 2 - 0.002, 0.012, 0.03, mk, 0.0, ())
            lump(B, F, u - 0.21, u + 0.21, v - 0.21, v + 0.21, 0.026, 0.04, mk, 0.012)
            lump(B, F, u - 0.09, u + 0.09, v - 0.09, v + 0.09, 0.044, 0.027, mk, 0.026)
    B.done()


def checker(x0, x1, z0, z1, seed, hole):
    """Vinyl tiles, blue and cream, on their black glue; some gone, most round where the tub fell."""
    r = rnd(seed)
    nx, nz = round((x1 - x0) / 0.4), round((z1 - z0) / 0.4)
    dx, dz = (x1 - x0) / nx, (z1 - z0) / nz
    B = Batch("FloorTile", 60)
    F = lambda u, v, w: (u, w, v)
    for i in range(nx):
        for j in range(nz):
            u, v = x0 + dx * i, z0 + dz * j
            d = math.hypot((u + dx / 2 - hole[0]) / 0.9, (v + dz / 2 - hole[1]) / 1.15)
            if r.random() < 0.012 or (d < 1.1 and r.random() < 0.45):
                continue
            mk = ("l_sky3" if r.random() < 0.9 else "l_nv") if (i + j) % 2 else ("l_cr" if r.random() < 0.88 else "l_gw2")
            lump(B, F, u + 0.0015, u + dx - 0.0015, v + 0.0015, v + dz - 0.0015, 0.0205, 0.003, mk, 0.011, () if d > 1.5 else (0, 1, 2, 3))
    B.done()


# ------------------------------------------------------------------------------ lamps
def troffer(x, y, z, live):
    """A fluorescent box in the hung ceiling: a steel tray, sockets, two tubes (one gone if dead)."""
    out, inn = K.rrect(-0.68, 0.68, -0.14, 0.14, 0.02, 3), K.rrect(-0.655, 0.655, -0.115, 0.115, 0.015, 3)
    K.loft_rings("FixtureTray", [[(x + u, yy, z + v) for (u, v) in P_] for (P_, yy) in ((out, y + 0.035), (out, y - 0.03), (inn, y - 0.03), (inn, y + 0.012))], "l_tw")
    for (q, dz) in enumerate((-0.055, 0.055)):
        if not live and q == 1:
            continue
        for e in (-0.625, 0.625):
            K.rb("TubeSocket", x + e - 0.02, x + e + 0.02, y - 0.036, y + 0.022, z + dz - 0.02, z + dz + 0.02, 0.006, "l_sd")
        K.tb("TubeLamp", (x - 0.61, y - 0.012, z + dz), (x + 0.61, y - 0.012, z + dz), 0.017, "tube" if live else "bulb_dead", 14)


def dome_lamp(x, y, z, state="on", rng=5.5, **kw):
    """A ceiling lamp: a brass pan, a milk glass bowl, a finial; its bulb burns inside the bowl."""
    K.revolve("LampPan", [(0.0, 0.0), (0.0, 0.175), (-0.012, 0.18), (-0.03, 0.172), (-0.036, 0.15), (-0.036, 0.0)], (x, y, z), "y", "l_br", 30)
    K.revolve("LampBowl", [(-0.034, 0.0), (-0.034, 0.152), (-0.06, 0.155), (-0.095, 0.135), (-0.125, 0.09), (-0.139, 0.0)], (x, y, z), "y", "bulb_dead" if state == "dead" else "lit", 28)
    K.revolve("LampFinial", [(-0.136, 0.0), (-0.136, 0.016), (-0.15, 0.018), (-0.162, 0.008), (-0.165, 0.0)], (x, y, z), "y", "l_br", 14)
    if state != "dead":
        fixture_light("bulb", (x, y - 0.1, z), state, rng=rng, **kw)


# ------------------------------------------------------------------------------ cloth
def heap(c, rx, ry, rz, mk, seed, sides=11, rings=3):
    """A soft crumpled lump of washing."""
    heap.n = getattr(heap, "n", 0) + 1
    c = (c[0], c[1] + 0.009 * (heap.n % 3), c[2])      # two in one basket do not share a bottom
    def f(p, i, k):
        q = Vector((p[0] - c[0], p[1] - c[1], p[2] - c[2]))
        n = 1 + 0.2 * H.N3((q.x / rx * 1.4, q.y, q.z / rz * 1.4), 1.0, seed) + 0.1 * _s(5 * math.atan2(q.z, q.x) + seed + q.y * 9)
        return (c[0] + q.x * rx * n, c[1] + max(0.0, q.y) * ry * n, c[2] + q.z * rz * n)
    return K.revolve("ClothHeap", [(0.0, 0.0), (0.0, 1.0)] + [(_s(_pi / 2 * k / rings), _c(_pi / 2 * k / rings) if k < rings else 0.0) for k in range(1, rings + 1)], c, "y", mk, sides, deform=f, sharp=75)


def dropped(x, y, z, sx, sz, yaw, mk, seed):
    """A piece of cloth fallen flat: folds running through it, its edge down on the floor."""
    nx, nz = 5, 4
    with K.sub((x, y, z), yaw=yaw):
        rows = []
        for j in range(nz + 1):
            row = []
            for i in range(nx + 1):
                u, v = 2 * i / nx - 1, 2 * j / nz - 1
                e = min(1.0, (1 - max(abs(u), abs(v))) * 4)
                h = 0.008 + e * 0.05 * abs(_s(u * 4 + v * 2.2 + seed) * 0.7 + H.N3((u * 1.6, v * 1.6, seed), 1.0, 2))
                w = 1 + 0.13 * _s(v * 5 + seed) * abs(u)
                row.append((u * sx * w, h, v * sz * (1 + 0.16 * _s(u * 4 + seed * 2))))
            rows.append(row)
        o = K.obj_from("ClothDrop", K.skin(rows, closed=False), [mk], 80)
        K.thicken(o, 0.005)
    return o


def stack(x0, x1, y, z0, z1, keys, seed):
    """Folded washing: every piece doubled over, its fold to the front."""
    r = rnd(seed)
    for mk in keys:
        h, e = r.uniform(0.04, 0.055), r.uniform(-0.012, 0.012)
        K.loft_rings("ClothFold", [[(x, y + h / 2 + v, z1 - 0.01 + u) for (u, v) in ((0.0, -h / 2), (0.0, -0.003), (-0.05, 0.0), (0.0, 0.003), (0.0, h / 2), (z0 - z1 + 0.03, h / 2), (z0 - z1 + 0.008, h / 4), (z0 - z1 + 0.008, -h / 4), (z0 - z1 + 0.03, -h / 2))] for x in (x0 + e, x1 + e)], mk, sharp=60)
        y += h + 0.001
    return y


def curtain(W, a0, a1, y0, y1, mk, seed, d=0.12):
    """One curtain gathered on its rings, hung in folds."""
    n, m = 12, 3
    rows = []
    for j in range(m + 1):
        v = j / m
        g = 1 - 0.14 * _s(_pi * min(1.0, v * 1.2)) + 0.05 * v
        rows.append([W.P((a0 + a1) / 2 + (a1 - a0) / 2 * g * (2 * i / n - 1), y1 - (y1 - y0) * v + 0.012 * _s(i * 1.3 + seed) * v, d + (0.016 + 0.02 * v) * _s(i * _pi / 1.5 + seed + 0.5 * _s(v * 4))) for i in range(n + 1)])
    o = K.obj_from("CurtainCloth", K.skin(rows, closed=False), [mk], 80)
    K.thicken(o, 0.005)


def curtains(W, a0, a1, y0, y1, mk, seed, torn=False, rod=None):
    """Curtains on a brass rod with turned ends and brackets; torn: one is gone, one hangs on."""
    r0, r1 = rod or (a0 - 0.32, a1 + 0.32)
    y = y1 + 0.3
    K.sweep_tube("CurtainRod", [W.P(r0, y, 0.12), W.P(r1, y, 0.12)], 0.012, "l_br", 12)
    for a in (r0, r1):
        K.ball3("CurtainKnob", W.P(a, y, 0.12), 0.026, "l_br", 14, rings=7)
    for a in (r0 + 0.09, r1 - 0.09):
        K.tb("CurtainHook", W.P(a, y, 0.0), W.P(a, y, 0.12), 0.009, "l_br", 10)
        K.tb("CurtainHook", W.P(a, y, 0.0), W.P(a, y, 0.03), 0.028, "l_br", 16)
    curtain(W, r0 + 0.02, r0 + 0.3, y0 - 0.3 + (0.45 if torn else 0.0), y - 0.012, mk, seed)
    if not torn:
        curtain(W, r1 - 0.3, r1 - 0.02, y0 - 0.3, y - 0.012, mk, seed + 3)


# ------------------------------------------------------------------------------ the machines
def washer(z0, seed, state="shut"):
    """A coin washer, 0.8 m wide, its door facing west. state: shut, open (the door swung out,
    washing hanging from the drum), gone (hoses and a clean square on the wall)."""
    zc, X = z0 + 0.4, 8.04
    if state == "gone":
        WE = WF("z", X1 - T, -1)
        for (y, mk) in ((0.62, "l_rd"), (0.74, "l_sky3")):
            K.tb("HoseCock", (X1 - T, y + 0.1, zc + 0.12 - y * 0.3), (X1 - T - 0.07, y + 0.1, zc + 0.12 - y * 0.3), 0.016, "l_br", 12)
            K.ball3("HoseTap", (X1 - T - 0.075, y + 0.1, zc + 0.12 - y * 0.3), 0.028, mk, 14, rings=7)
            K.sweep_tube("Hose", K.smooth_path([(X1 - T - 0.06, y + 0.08, zc + 0.12 - y * 0.3), (X1 - T - 0.07, y - 0.15, zc + 0.1 - y * 0.3), (X1 - T - 0.14, 0.2, zc + 0.1 - y * 0.2), (X1 - T - 0.26, 0.04, zc + 0.5 - y * 0.9), (X1 - T - 0.44, 0.036, zc + 0.9 - y * 1.5)], 5), 0.015, "l_rb", 10)
        K.revolve("FloorDrain", [(0.0, 0.0), (0.0, 0.09), (0.034, 0.09), (0.04, 0.08), (0.031, 0.065), (0.031, 0.0)], (X + 0.3, 0.0, zc), "y", "l_gm", 24)
        B = Batch("DrainSlot")
        for k in range(4):
            B.plate(lambda u, v, w: (u, 0.026 + w, v), [(X + 0.25, zc - 0.045 + k * 0.026), (X + 0.35, zc - 0.045 + k * 0.026), (X + 0.35, zc - 0.033 + k * 0.026), (X + 0.25, zc - 0.033 + k * 0.026)], 0.0, 0.0115, "l_bk", 0.0)
        B.done()
        return
    F = lambda u, v, w: (X - w, v, zc + u)
    r = rnd(seed)
    white = "l_tw"
    o = K.obj_from("WasherShell", K.skin([[F(u, v, w) for (u, v) in K.rrect(-0.39, 0.39, 0.06, 0.95, 0.03, 3)] for w in (-0.0145, -0.3, -0.645)], cap1=True), [white], 40)
    K.rust_on(o, white, seed, 0.6, low=0.1, k=4.0, L=0.8, **L_RUST)
    o = K.plate("WasherFront", K.rrect(-0.385, 0.385, 0.07, 0.945, 0.028, 2), [circ(0.0, 0.45, 0.222, 24)], F, -0.014, 0.002, white)
    K.rust_on(o, white, seed + 7, 0.52, low=0.12, k=5.0, L=0.8, **L_RUST)
    K.rb("WasherPlinth", X + 0.05, X + 0.62, 0.012, 0.075, zc - 0.36, zc + 0.36, 0.008, "l_gm")
    K.revolve("WasherDrum", [(0.31, 0.0), (0.31, 0.228), (0.006, 0.228), (-0.002, 0.212), (0.02, 0.206), (0.3, 0.2), (0.3, 0.0)], (X, 0.45, zc), "x", "l_sl", 16)
    K.hoop("WasherGasket", [(0.006, 0.22), (-0.018, 0.21), (0.004, 0.194)], (X, 0.45, zc), "x", "l_rb", 24)
    heap((X + 0.16, 0.27, zc), 0.13, 0.17 if state == "shut" else 0.12, 0.16, r.choice(("l_rd", "l_sky3", "l_ye3", "l_gn", "l_pk")), seed)

    def door(ox):
        K.hoop("WasherDoor", [(0.004, 0.188), (-0.026, 0.188), (-0.042, 0.218), (-0.03, 0.255), (0.004, 0.262)], (ox, 0.0, 0.29), "x", "l_ch", 28)
        K.revolve("WasherGlass", [(-0.03, 0.0), (-0.024, 0.12), (-0.006, 0.195), (0.0, 0.195), (-0.022, 0.0)], (ox, 0.0, 0.29), "x", "city_glass_dirty", 24)
        K.loft_rings("WasherPull", [[(ox - 0.036 - d, v, 0.5 + u) for (u, v) in K.rrect(-a, a, -0.055, 0.055, 0.012, 3)] for (d, a) in ((0.0, 0.018), (0.02, 0.02), (0.034, 0.016))], "l_rb")
        for v in (-0.07, 0.07):
            K.rb("WasherHinge", ox - 0.028, ox - 0.003, v - 0.022, v + 0.022, -0.005, 0.05, 0.006, "l_sl")
    with K.sub((X - 0.004, 0.45, zc - 0.29), yaw=-112 if state == "open" else 0.0):
        door(0.0)
    if state == "open":       # something wet hangs out over the rim
        mk = r.choice(("l_sky3", "l_or", "l_rd"))
        pr = [(0.12, 0.31), (0.03, 0.265), (-0.02, 0.268), (-0.045, 0.24), (-0.05, 0.17), (-0.052, 0.1), (-0.07, 0.04), (-0.13, 0.03)]
        o = K.obj_from("ClothDrip", K.skin([[(X + p[0] + 0.012 * _s(i * 2.1 + k), p[1] + 0.008 * _s(i * 1.7), zc - 0.12 + 0.26 * i / 8 * (1 + 0.05 * k)) for i in range(9)] for k, p in enumerate(pr)], closed=False), [mk], 80)
        K.thicken(o, 0.008)
    # the panel: a dial, a coin slide with its quarters slots, a soap drawer, the card that says how
    B = Batch("WasherPanel")
    B.plate(F, K.rrect(-0.35, 0.35, 0.765, 0.915, 0.015, 2), 0.0, 0.012, "l_nv", 0.0)
    B.plate(F, K.rrect(-0.33, -0.12, 0.785, 0.895, 0.01, 2), 0.0, 0.024, "l_ch", 0.0)
    for k in range(3):
        B.plate(F, [(-0.3 + k * 0.055, 0.8), (-0.292 + k * 0.055, 0.8), (-0.292 + k * 0.055, 0.845), (-0.3 + k * 0.055, 0.845)], 0.0, 0.0305, "l_bk", 0.0)
    B.plate(F, K.rrect(-0.28, -0.17, 0.855, 0.885, 0.006, 2), 0.0, 0.034, "l_rd", 0.0)
    B.plate(F, K.rrect(-0.08, 0.13, 0.8, 0.88, 0.006, 2), 0.0, 0.0185, "l_pa", 0.0)
    for k in range(3):
        B.plate(F, [(-0.065, 0.858 - k * 0.02), (0.05 + 0.02 * (k % 2), 0.858 - k * 0.02), (0.05 + 0.02 * (k % 2), 0.866 - k * 0.02), (-0.065, 0.866 - k * 0.02)], 0.0, 0.025, "l_sd", 0.0)
    B.plate(F, K.rrect(-0.07, 0.07, 0.12, 0.175, 0.01, 2), 0.0, 0.012, "l_sky3", 0.0)
    B.done()
    K.revolve("WasherDial", [(0.0, 0.05), (-0.02, 0.05), (-0.024, 0.046), (-0.024, 0.03), (-0.045, 0.026), (-0.048, 0.0)], (X - 0.01, 0.84, zc + 0.24), "x", "l_ch", 24)
    K.rb("WasherPointer", X - 0.062, X - 0.05, 0.836, 0.885, zc + 0.236, zc + 0.244, 0.003, "l_rd")
    K.text_mesh("WasherNo", str(1 + round((z0 - 0.8) / 0.8)), 0.04, lambda u, v, w: F(u, 0.147 + v, 0.0115 + w), 0.0085, "l_pa", bold=0.004)
    # the riser behind, the coin box on the lid
    o = K.loft_rings("WasherRiser", [[(x, y, zc + e) for (x, y) in ((8.5, 0.945), (8.525, 1.06), (8.55, 1.088), (8.672, 1.088), (8.672, 0.945))] for e in (-0.37, 0.37)], "l_sky2")
    W2 = lambda u, v, w: (8.5 + 0.0217 * (v / 0.1) - w, 0.945 + v, zc + u)
    K.text_mesh("WasherSay", ("SOAK", "SPIN", "PRAY", "SUDS", "RINSE", "GRIND", "SHAKE")[int(round((z0 - 0.8) / 0.8)) % 7], 0.06, lambda u, v, w: W2(u - 0.1, 0.06 + v, w), 0.008, "l_rdk", bold=0.006)
    K.rb("WasherCoins", 8.1, 8.24, 0.94, 1.1, zc + 0.12, zc + 0.3, 0.014, "l_rd")
    K.rb("WasherCoinLip", 8.088, 8.12, 1.03, 1.06, zc + 0.17, zc + 0.25, 0.004, "l_ch")
    K.revolve("WasherLock", [(0.0, 0.018), (-0.008, 0.018), (-0.012, 0.012), (-0.012, 0.0)], (8.101, 0.99, zc + 0.21), "x", "l_ch", 16)


def dryer_bank():
    """Ten dryers two high, gold enamel, the fronts pierced for their drums; one door open, one
    burned out. The ducts along the top go out through the partition."""
    X0, X2, ZF_ = 5.05, 8.55, PZ - 0.62
    F = lambda u, v, w: (u, v, ZF_ - w)
    gold = "l_ye"
    o = K.obj_from("DryerShell", K.skin([[(u, v, z) for (u, v) in K.rrect(X0, X2, 0.015, 1.95, 0.03, 3)] for z in (ZF_ + 0.0135, PZ - 0.01)], cap1=True), [gold], 40)
    r = rnd(7650)
    for k in range(5):
        a0, a1 = X0 + 0.7 * k + 0.003, X0 + 0.7 * (k + 1) - 0.003
        xc = (a0 + a1) / 2
        o = K.plate("DryerFront", K.rrect(a0, a1, 0.13, 1.947, 0.02, 2), [circ(xc, y, 0.222, 22) for y in (0.55, 1.45)], F, -0.013, 0.003, gold)
        for (j, y) in enumerate((0.55, 1.45)):
            burned, swung = (k, j) == (2, 1), (k, j) == (3, 0)
            K.revolve("DryerDrum", [(0.37, 0.0), (0.37, 0.23), (0.008, 0.23), (0.0, 0.212), (0.02, 0.208), (0.36, 0.205), (0.36, 0.0)], (xc, y, ZF_), "z", "l_bk" if burned else "l_st", 14)
            if not burned and (k + j) % 2:
                heap((xc, y - 0.19, ZF_ + 0.17), 0.15, 0.13, 0.12, r.choice(("l_rd", "l_sky3", "l_or", "l_pk", "l_gn")), k * 3 + j, sides=16)
            G = lambda u, v, w: (0.27 + u, v, -w)
            with K.sub((xc - 0.27, y, ZF_ - 0.004), yaw=108 if swung else 0.0):
                K.plate("DryerDoor", K.rrect(-0.265, 0.265, -0.265, 0.265, 0.09, 3), [circ(0.0, 0.0, 0.19, 20)], G, 0.004, 0.028, "l_cr")
                K.hoop("DryerRing", [(-0.026, 0.185), (-0.042, 0.19), (-0.042, 0.21), (-0.026, 0.216)], (0.27, 0.0, 0.0), "z", "l_ch", 24)
                if not burned:
                    K.revolve("DryerGlass", [(-0.03, 0.0), (-0.016, 0.192), (-0.01, 0.192), (-0.022, 0.0)], (0.27, 0.0, 0.0), "z", "city_glass_dirty", 22)
                K.sweep_tube("DryerPull", ([(0.49, -0.07, -0.026), (0.49, -0.056, -0.056), (0.49, 0.056, -0.056), (0.49, 0.07, -0.026)]), 0.009, "l_ch", 10)
            if burned:
                o = K.plate("DryerSoot", [(xc + (0.23 + 0.1 * max(0.0, _s(t)) + 0.035 * _s(5 * t + 1)) * _c(t), y + (0.235 + 0.16 * max(0.0, _s(t)) + 0.03 * _s(7 * t)) * _s(t)) for t in [2 * _pi * q / 40 for q in range(40)]], [circ(xc, y, 0.215, 28)], F, 0.026, 0.042, "l_gm")
        B = Batch("DryerPanel")
        B.plate(F, K.rrect(xc - 0.3, xc + 0.3, 0.925, 1.075, 0.015, 3), 0.0, 0.016, "l_nv", 0.0)
        B.plate(F, K.rrect(xc + 0.08, xc + 0.25, 0.95, 1.05, 0.01, 2), 0.0, 0.028, "l_ch", 0.0)
        for q in range(2):
            B.plate(F, [(xc + 0.12 + q * 0.06, 0.965), (xc + 0.128 + q * 0.06, 0.965), (xc + 0.128 + q * 0.06, 1.01), (xc + 0.12 + q * 0.06, 1.01)], 0.0, 0.0345, "l_bk", 0.0)
        B.plate(F, K.rrect(xc - 0.07, xc + 0.05, 0.95, 1.05, 0.006, 2), 0.0, 0.0225, "l_pa", 0.0)
        B.done()
        K.text_mesh("DryerNo", str(8 + k), 0.055, lambda u, v, w: F(xc - 0.01 - u, 1.0 + v, 0.0215 + w), 0.0085, "l_rdk", bold=0.005)
        K.revolve("DryerDial", [(0.0, 0.042), (-0.02, 0.042), (-0.023, 0.036), (-0.04, 0.02), (-0.042, 0.0)], (xc - 0.19, 1.0, ZF_ - 0.014), "z", "l_ch", 22)
        K.hoop("DryerStub", [(0.0, 0.075), (0.0, 0.062), (0.14, 0.062), (0.14, 0.075)], (xc, 1.94, PZ - 0.3), "y", "l_sl", 18)
    K.rb("DryerKick", X0 + 0.02, X2 - 0.02, 0.03, 0.125, ZF_ + 0.03, ZF_ + 0.06, 0.004, "l_gm")
    # the duct: spiral pipe in lengths with beads, an elbow up, out through the wall
    R = 0.09
    z = PZ - 0.3
    K.sweep_tube("DryerDuct", K.smooth_path([(5.28, 2.12, z), (6.4, 2.12, z), (7.9, 2.12, z), (8.08, 2.16, z), (8.16, 2.3, z), (8.18, 2.46, z + 0.04), (8.18, 2.56, z + 0.14), (8.18, 2.58, PZ - 0.005)], 5), R, "l_sl", 20)
    for x in (5.28, 5.9, 6.6, 7.3, 7.88):
        K.hoop("DuctBead", [(-0.018, R - 0.004), (-0.018, R + 0.008), (0.018, R + 0.008), (0.018, R - 0.004)], (x, 2.12, z), "x", "l_st", 20)
    K.hoop("DuctCollar", [(-0.03, R - 0.004), (-0.03, R + 0.03), (0.0, R + 0.045), (0.0, R - 0.004)], (8.18, 2.58, PZ - 0.012), "z", "l_st", 20)
    for x in (5.6, 7.1):        # straps up to the slab
        K.hoop("DuctStrap", [(-0.012, R - 0.004), (-0.012, R + 0.009), (0.012, R + 0.009), (0.012, R - 0.004)], (x, 2.12, z), "x", "l_gm", 18)
        K.tb("DuctStrap", (x, 2.12 + R, z), (x, 3.68, z), 0.006, "l_gm", 6)
    heap((5.75, 1.945, PZ - 0.42), 0.16, 0.1, 0.11, "l_gw2", 5)
    K.rb("SoapBoxOld", 7.55, 7.75, 1.945, 2.2, PZ - 0.5, PZ - 0.42, 0.008, "l_or")


def folding_table():
    """A laminate table with a steel edge on splayed pipe legs."""
    top = lambda e, y: [(u, y, v) for (u, v) in K.rrect(4.3 - e, 6.3 + e, 2.6 - e, 3.6 + e, 0.05, 5)]
    K.loft_rings("FoldTop", [top(-0.012, 0.824), top(0.0, 0.83), top(0.0, 0.872), top(-0.006, 0.88)], "l_cr")
    K.loft_rings("FoldEdge", [top(-0.01, 0.834), top(0.008, 0.834), top(0.011, 0.84), top(0.008, 0.846), top(0.011, 0.852), top(0.008, 0.858), top(0.011, 0.864), top(0.006, 0.87), top(-0.01, 0.87)], "l_ch")
    for x in (4.5, 6.1):
        s = -1 if x < 5 else 1
        for z in (2.78, 3.42):
            e = -1 if z < 3 else 1
            f = (x + s * 0.09, 0.035, z + e * 0.07)
            K.tb("FoldLeg", f, (x, 0.828, z), 0.02, "l_ch", 14)
            K.revolve("FoldFoot", [(-0.014, 0.0), (-0.014, 0.032), (0.0, 0.034), (0.014, 0.02), (0.014, 0.0)], f, "y", "l_rb", 16)
            K.revolve("FoldFlange", [(-0.012, 0.0), (-0.012, 0.03), (0.0, 0.055), (0.0, 0.0)], (x, 0.828, z), "y", "l_st", 18)
        K.tb("FoldBrace", (x + s * 0.067, 0.24, 2.728), (x + s * 0.067, 0.24, 3.472), 0.012, "l_ch", 10)
    K.tb("FoldBrace", (4.433, 0.24, 3.1), (6.167, 0.24, 3.1), 0.012, "l_ch", 10)


def laundry_basket(x, y, z, yaw):
    """A plastic basket, slots down its sides, washing in it."""
    with K.sub((x, y, z), yaw=yaw):
        ring = lambda a, b, yy, rr=0.06: [(u, yy, v) for (u, v) in K.rrect(-a, a, -b, b, rr, 5)]
        K.loft_rings("Basket", [ring(0.235, 0.16, 0.0), ring(0.28, 0.2, 0.24), ring(0.305, 0.225, 0.245), ring(0.31, 0.23, 0.262), ring(0.3, 0.22, 0.27), ring(0.27, 0.19, 0.265), ring(0.225, 0.15, 0.02)], "l_sky3")
        B = Batch("BasketSlot")
        for s in (-1, 1):
            for k in range(8):
                u = -0.175 + 0.05 * k
                B.plate(lambda a, v, w: (a, v, s * (0.16 + 0.04 * v / 0.24 + w)), [(u - 0.012, 0.05), (u + 0.012, 0.05), (u + 0.012, 0.19), (u - 0.012, 0.19)], -0.004, 0.0065, "l_nv2", 0.001)
            for k in range(5):
                u = -0.09 + 0.045 * k
                B.plate(lambda a, v, w: (s * (0.235 + 0.045 * v / 0.24 + w), v, a), [(u - 0.011, 0.05), (u + 0.011, 0.05), (u + 0.011, 0.19), (u - 0.011, 0.19)], -0.004, 0.0065, "l_nv2", 0.001)
        B.done()
        heap((-0.08, 0.2, 0.02), 0.15, 0.17, 0.13, "l_rd", 3)
        heap((0.12, 0.2, -0.03), 0.13, 0.13, 0.13, "l_ye3", 8)
        with K.sub((0.23, 0.265, 0.1), yaw=-90):
            sock(lambda u, v, w: (u - 0.03, 0.01 + v + 0.01, -0.06 - w - 0.02 * abs(v)), "l_wh", 0.8, "l_rd")


def wire_cart(pole=True, legs=0.42):
    """A chrome wire laundry cart: local frame, its basket's bottom at y 0, 0.6 x 0.4 x 0.7."""
    w, d, h = 0.29, 0.34, 0.4
    loop = lambda e, y: [(-w - e, y, -d - e), (w + e, y, -d - e), (w + e, y, d + e), (-w - e, y, d + e)]
    K.sweep_tube("CartRim", K.smooth_path(loop(0.005, h - 0.008) + loop(0.005, h - 0.008)[:1], 1), 0.011, "l_ch", 10)
    for y in (0.0, 0.1, 0.2, 0.3):
        K.sweep_tube("CartWire", loop(0.0, y) + loop(0.0, y)[:1], 0.0045, "l_ch", 6)
    for i in range(8):
        x = -w + 2 * w * i / 7
        K.sweep_tube("CartWire", [(x, h - 0.01, -d), (x, 0.0, -d), (x, 0.0, d), (x, h - 0.01, d)], 0.0036, "l_ch", 5)
    for i in range(1, 9):
        z = -d + 2 * d * i / 9
        for s in (-1, 1):
            K.sweep_tube("CartWire", [(s * w, h - 0.01, z), (s * w, 0.0, z)], 0.0036, "l_ch", 5)
    for z in (-0.17, 0.0, 0.17):
        K.sweep_tube("CartWire", [(-w, -0.002, z), (w, -0.002, z)], 0.0045, "l_ch", 6)
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = sx * (w - 0.03), sz * (d - 0.05)
            K.tb("CartLeg", (x, h - 0.02 if pole else 0.0, z), (x, -legs + 0.09, z), 0.011, "l_ch", 10)
            K.rb("CartFork", x - 0.02, x + 0.02, -legs + 0.05, -legs + 0.095, z - 0.018, z + 0.018, 0.005, "l_st")
            K.revolve("CartWheel", [(-0.012, 0.0), (-0.012, 0.028), (-0.008, 0.035), (0.008, 0.035), (0.012, 0.028), (0.012, 0.0)], (x, -legs + 0.036, z), "x", "l_rb", 18)
    for s in (-1, 1):
        K.tb("CartBrace", (-w + 0.03, -legs + 0.14, s * (d - 0.05)), (w - 0.03, -legs + 0.14, s * (d - 0.05)), 0.007, "l_ch", 8)
    if pole:
        z = d - 0.05
        K.sweep_tube("CartPole", K.smooth_path([(w - 0.03, h - 0.02, z), (w - 0.03, 1.2, z), (w - 0.05, 1.275, z), (w - 0.12, 1.285, z), (-w + 0.12, 1.285, z), (-w + 0.05, 1.275, z), (-w + 0.03, 1.2, z), (-w + 0.03, h - 0.02, z)], 4), 0.01, "l_ch", 10)


def hanger(x, y, z, yaw, mk="l_sl"):
    with K.sub((x, y, z), yaw=yaw):
        K.sweep_tube("Hanger", K.smooth_path([(0.022, 0.028, 0), (0.0, 0.05, 0), (-0.022, 0.03, 0), (0.0, 0.0, 0), (0.0, -0.03, 0)], 4) + [(0.0, -0.035, 0), (0.2, -0.15, 0), (-0.2, -0.15, 0), (0.0, -0.032, 0)], 0.003, mk, 5)


def carts():
    with clutter("Cart", col=("fixed", (5.9, 6.5, 0.42, 0.82, 0.9, 1.6)), separate=True):
        with K.sub((6.2, 0.42, 1.25)):
            wire_cart()
        for (x, yaw) in ((6.02, 80), (6.12, 96), (6.33, 70)):
            hanger(x, 1.663, 1.54, yaw)
        heap((6.12, 0.43, 1.12), 0.17, 0.3, 0.19, "l_sky3", 12)
        heap((6.3, 0.438, 1.36), 0.15, 0.22, 0.17, "l_wh", 17)
        heap((6.3, 0.446, 1.08), 0.14, 0.17, 0.14, "l_or", 21)
    # the second one was bowled over by the blast in front of the bench (no body then, none now)
    with K.sub((1.28, 0.318, 1.5), yaw=22):
        with K.sub((0, 0, 0), roll=90):
            wire_cart(False, 0.27)
    heap((1.02, 0.02, 1.42), 0.17, 0.16, 0.2, "l_rd", 31)
    dropped(0.68, 0.0205, 1.35, 0.2, 0.15, 30, "l_ye2", 4)


# ------------------------------------------------------------------------------ more fittings
def back_of(W, a, y, d=0.0):
    """place(u, v, w) on face W with u to a reader's right, from the point a, y."""
    s = SIDE[(W.axis, W.out)]
    return lambda u, v, w: W.P(a + s * u, y + v, d + w)


class Ceiling:
    """A ceiling at height h as a wall face for tiles(): a = x, y = z, d hangs down."""
    axis, out = "x", 0

    def __init__(self, h):
        self.h = h

    def P(self, a, y, d):
        return (a, self.h - d, y)


def plank_ceiling(x0, x1, z0, z1, h, holes, keys, seed, ph=0.16):
    tiles("CeilPlank", Ceiling(h), x0, x1, z0, z1, 2.1, ph, holes, lambda a, y, r: r.choices(keys, (0.86, 0.14))[0], seed, w=0.014, b=0.006, g=0.004, chip=0.0, gone=lost(Ceiling(h), seed, level=0.6, k=0.9))


def inner_casing(Wi, a0, a1, y0, y1, mk):
    """Boards round an open window inside (a boarded one has detail.py's frame)."""
    B = Batch("InCasing")
    for (u, v, p, q) in ((a0 - 0.062, a0, y0, y1), (a1, a1 + 0.062, y0, y1), (a0 - 0.062, a1 + 0.062, y1, y1 + 0.062)):
        B.plate(Wi.P, [(u, p), (v, p), (v, q), (u, q)], 0.0, 0.03, mk, 0.005)
    B.plate(Wi.P, [(a0 - 0.1, y0 - 0.042), (a1 + 0.1, y0 - 0.042), (a1 + 0.1, y0 - 0.002), (a0 - 0.1, y0 - 0.002)], 0.0, 0.09, mk, 0.008)
    B.done()


def tub():
    """The cast iron bathtub that came down with the floor: a hollow shell, rolled rim, claw feet,
    taps, a plug on its chain; slab pieces and a snapped joist in it. Same body as before."""
    x0, x1, z0, z1 = 1.5, 2.26, 3.04, 4.56
    xm = (x0 + x1) / 2
    R = lambda e, f, r, y: [(u, y, v) for (u, v) in K.rrect(x0 + e, x1 - e, z0 + f, z1 - f, r, 8)]
    with clutter("Tub", col=("hull", ("TubBody",)), separate=True):
        o = K.loft_rings("TubBody", [R(0.07, 0.09, 0.24, 0.17), R(0.055, 0.07, 0.252, 0.24), R(0.028, 0.038, 0.275, 0.42), R(0.0, 0.0, 0.3, 0.66), R(0.06, 0.06, 0.24, 0.66), R(0.085, 0.1, 0.22, 0.45), R(0.12, 0.15, 0.18, 0.33), R(0.18, 0.22, 0.14, 0.3)], "l_tw", sharp=60)
        K.rust_on(o, "l_tw", 4, 0.5, k=3.6, L=1.0, **L_RUST)
        K.loft_rings("TubRim", [R(0.05, 0.05, 0.25, 0.655), R(-0.026, -0.026, 0.326, 0.65), R(-0.036, -0.036, 0.336, 0.664), R(-0.034, -0.034, 0.334, 0.684), R(-0.018, -0.018, 0.318, 0.698), R(0.035, 0.035, 0.265, 0.7), R(0.056, 0.056, 0.244, 0.692), R(0.062, 0.062, 0.238, 0.655)], "l_tw", cap=False, sharp=70)
        K.loft_rings("TubScum", [R(0.15, 0.2, 0.15, 0.29), R(0.148, 0.19, 0.16, 0.3155), R(0.2, 0.25, 0.12, 0.3165)], "l_gw")
        for (x, sx) in ((x0 + 0.17, -1), (x1 - 0.17, 1)):
            for (z, sz) in ((z0 + 0.24, -1), (z1 - 0.24, 1)):
                K.sweep_tube("TubLeg", K.smooth_path([(x, 0.24, z), (x + sx * 0.05, 0.16, z + sz * 0.04), (x + sx * 0.03, 0.09, z + sz * 0.02), (x + sx * 0.05, 0.055, z + sz * 0.04)], 4), 0.034, "l_br", 12, r1=0.024)
                K.ball3("TubClaw", (x + sx * 0.05, 0.048, z + sz * 0.04), 0.034, "l_br", 14, ribs=4, rib=0.2, rings=7)
        tz = z1 - 0.005
        for (dx, mk) in ((-0.13, "l_rd"), (0.13, "l_sky3")):
            K.revolve("TubTap", [(0.69, 0.0), (0.69, 0.03), (0.71, 0.028), (0.72, 0.016), (0.79, 0.014), (0.8, 0.022), (0.812, 0.02), (0.812, 0.0)], (xm + dx, 0.0, tz), "y", "l_ch", 18)
            for q in range(4):
                t = _pi / 4 + q * _pi / 2
                K.tb("TubTapArm", (xm + dx, 0.806, tz), (xm + dx + 0.045 * _c(t), 0.806, tz + 0.045 * _s(t)), 0.008, "l_ch", 10, r1=0.011)
            K.ball3("TubTapCap", (xm + dx, 0.815, tz), 0.014, mk, 12, rings=6)
        K.sweep_tube("TubSpout", K.smooth_path([(xm, 0.69, tz), (xm, 0.77, tz), (xm, 0.815, tz - 0.04), (xm, 0.81, tz - 0.12), (xm, 0.77, tz - 0.16)], 5), 0.019, "l_ch", 14)
        K.revolve("TubWaste", [(0.31, 0.0), (0.31, 0.04), (0.3295, 0.04), (0.333, 0.032), (0.3275, 0.026), (0.3275, 0.0)], (xm, 0.0, z1 - 0.42), "y", "l_ch", 20)
        K.sweep_tube("TubChain", K.smooth_path([(xm, 0.69, z1 - 0.045), (xm + 0.02, 0.52, z1 - 0.12), (xm + 0.06, 0.345, z1 - 0.25), (xm + 0.1, 0.325, z1 - 0.46)], 5), 0.0045, "l_ch", 6)
        K.revolve("TubPlug", [(0.312, 0.0), (0.312, 0.028), (0.334, 0.032), (0.34, 0.026), (0.34, 0.0)], (xm + 0.11, 0.0, z1 - 0.5), "y", "l_rb", 16)
        K.sweep_tube("TubWastePipe", [(xm, 0.0, z1 - 0.42), (xm, 0.2, z1 - 0.42)], 0.028, "l_ch", 14)
        for k, (x, z, s, yw) in enumerate(((x0 + 0.31, z0 + 0.5, 0.15, 25), (x1 - 0.27, z0 + 0.82, 0.11, -40), (x0 + 0.34, z0 + 1.0, 0.08, 70))):
            K.broken_slab("TubChunk", K.shatter(s, 40 + k), 0.07 - 0.012 * k, "l_wd" if k == 0 else "l_cn", "l_cd", 50 + k, c=(x, 0.322, z), yaw=yw, tip=0.02, lean=0.015)
        K.board("TubJoist", (xm - 0.66, 0.728, z0 + 0.24), (xm + 0.55, 0.76, z0 + 0.63), 0.1, 0.05, (0, 1, 0), "l_wdk", "l_gw", 3, 0.2)


def kitchen():
    """Apartment B's laminate table, a stool pushed back and one on its side."""
    with clutter("KitchenTable", col=("fixed", (5.7, 6.75, 4.7, 4.76, 3.05, 3.8)), separate=True):
        R = lambda e, y: [(u, y, v) for (u, v) in K.rrect(5.7 + e, 6.75 - e, 3.05 + e, 3.8 - e, 0.09 - e, 6)]
        K.loft_rings("KitchenTop", [R(0.012, 4.702), R(0.004, 4.71), R(0.004, 4.752), R(0.012, 4.76)], "l_rd")
        K.loft_rings("KitchenEdge", [R(0.02, 4.712), R(0.0, 4.712), R(-0.003, 4.72), R(0.0, 4.727), R(-0.003, 4.735), R(0.0, 4.742), R(0.02, 4.748)], "l_ch", cap=False)
        K.rb("KitchenApron", 5.78, 6.67, 4.63, 4.704, 3.13, 3.72, 0.01, "l_cr")
        for (x, s) in ((5.84, -1), (6.61, 1)):
            for (z, e) in ((3.18, -1), (3.67, 1)):
                K.tb("KitchenLeg", (x + s * 0.06, 4.024, z + e * 0.05), (x, 4.66, z), 0.016, "l_ch", 14, r1=0.021)
                K.revolve("KitchenFoot", [(0.0, 0.0), (0.0, 0.024), (0.02, 0.024), (0.026, 0.016), (0.026, 0.0)], (x + s * 0.06, 4.01, z + e * 0.05), "y", "l_rb", 14)
        K.revolve("Mug", [(0.0, 0.0), (0.0, 0.036), (0.09, 0.04), (0.09, 0.034), (0.012, 0.03), (0.012, 0.0)], (6.4, 4.759, 3.3), "y", "l_sky3", 20)
        K.sweep_tube("MugEar", K.smooth_path([(6.436, 4.833, 3.3), (6.468, 4.825, 3.3), (6.466, 4.785, 3.3), (6.434, 4.778, 3.3)], 4), 0.006, "l_sky3", 8)
        K.revolve("Plate", [(0.0, 0.0), (0.0, 0.06), (0.014, 0.105), (0.02, 0.105), (0.012, 0.058), (0.012, 0.0)], (6.05, 4.759, 3.45), "y", "l_tw", 26)
    def stool():
        K.revolve("StoolSeat", [(0.43, 0.0), (0.43, 0.165), (0.44, 0.172), (0.452, 0.168), (0.46, 0.172), (0.475, 0.172), (0.49, 0.155), (0.5, 0.11), (0.502, 0.0)], (0, 0, 0), "y", "l_rd", 28)
        K.hoop("StoolBand", [(0.436, 0.165), (0.436, 0.1755), (0.456, 0.1755), (0.456, 0.165)], (0, 0, 0), "y", "l_ch", 28)
        for k in range(4):
            t = _pi / 4 + k * _pi / 2
            K.tb("StoolLeg", (0.2 * _c(t), 0.014, 0.2 * _s(t)), (0.11 * _c(t), 0.435, 0.11 * _s(t)), 0.012, "l_ch", 12)
        K.hoop("StoolRing", [(0.16 + 0.008 * _s(q), 0.168 + 0.008 * _c(q)) for q in [2 * _pi * k / 8 for k in range(8)]], (0, 0, 0), "y", "l_ch", 28)
    with K.sub((6.2, 4.0, 4.28), yaw=12):
        stool()
    with K.sub((5.3, 4.186, 3.2), yaw=35):
        with K.sub((0, 0, 0), roll=93):
            stool()


def soap_machine():
    """Little boxes of soap behind a window, a pull for each; a change machine beside it."""
    W = WF("x", PZ, -1)
    P = back_of(W, 1.45, 0.0)
    K.loft_rings("SoapCase", [[P(u, v, d) for (u, v) in K.rrect(-0.45 + e, 0.45 - e, 0.9 + e, 2.0 - e, 0.07, 6)] for (d, e) in ((0.008, 0.0), (0.19, 0.0), (0.215, 0.012), (0.22, 0.03))], "l_rd")
    B = Batch("SoapFront")
    B.plate(P, K.rrect(-0.4, 0.4, 1.36, 1.8, 0.03, 4), 0.2, 0.2335, "l_ch", 0.008)
    B.plate(P, K.rrect(-0.375, 0.375, 1.385, 1.775, 0.02, 3), 0.2, 0.2395, "l_nv2", 0.0)
    B.plate(P, K.rrect(-0.34, 0.34, 1.83, 1.95, 0.03, 4), 0.2, 0.232, "l_cr", 0.005)
    B.plate(P, K.rrect(-0.36, 0.36, 0.94, 1.1, 0.03, 4), 0.2, 0.2325, "l_ch", 0.006)
    B.plate(P, K.rrect(-0.33, 0.33, 0.965, 1.075, 0.02, 3), 0.2, 0.2385, "l_bk", 0.0)
    names = (("FOAM", "l_or", "l_tw"), ("BLIP", "l_sky", "l_rdk"), ("SCRUB", "l_ye3", "l_nv2"), ("GLOSS", "l_gn", "l_cr"))
    for k, (nm, mk, tx) in enumerate(names):
        u = -0.28 + 0.1867 * k
        for row in (0, 1):
            if (k, row) in ((1, 1), (3, 1), (3, 0)):
                continue
            v = 1.4 + 0.185 * row
            B.plate(P, [(u - 0.07, v), (u + 0.07, v), (u + 0.07, v + 0.16), (u - 0.07, v + 0.16)], 0.2, 0.262, mk, 0.006)
            B.plate(P, circ(u, v + 0.085, 0.052, 14), 0.25, 0.2685, tx if tx in ("l_tw", "l_cr") else "l_cr", 0.0)
            K.text_mesh("SoapName", nm, 0.029, lambda a, b, w, u=u, v=v: P(u + a, v + 0.085 + b, 0.268 + w), 0.0085, "l_rdk", bold=0.003)
        B.plate(P, K.rrect(u - 0.035, u + 0.035, 1.24, 1.32, 0.012, 3), 0.2, 0.236, "l_ch", 0.0)
        B.plate(P, [(u - 0.004, 1.275), (u + 0.004, 1.275), (u + 0.004, 1.31), (u - 0.004, 1.31)], 0.23, 0.2425, "l_bk", 0.0)
        c, e = P(u, 1.19, 0.212), P(u, 1.19, 0.262)
        K.tb("SoapPull", c, e, 0.009, "l_ch", 10)
        K.ball3("SoapPull", e, 0.021, "l_ch", 14, rings=7)
    B.done()
    K.text_mesh("SoapSay", "SOAP 10c", 0.075, lambda a, b, w: P(a, 1.89 + b, 0.2315 + w), 0.0085, "l_rdk", bold=0.006)
    P = back_of(W, 2.55, 0.0)
    K.loft_rings("ChangeCase", [[P(u, v, d) for (u, v) in K.rrect(-0.35 + e, 0.35 - e, 1.0 + e, 1.9 - e, 0.05, 5)] for (d, e) in ((0.008, 0.0), (0.155, 0.0), (0.175, 0.01), (0.18, 0.025))], "l_sl")
    B = Batch("ChangeFront")
    B.plate(P, K.rrect(-0.29, 0.29, 1.58, 1.84, 0.02, 3), 0.17, 0.194, "l_nv", 0.004)
    B.plate(P, K.rrect(-0.17, 0.17, 1.42, 1.53, 0.015, 3), 0.17, 0.198, "l_ch", 0.005)
    B.plate(P, [(-0.12, 1.468), (0.12, 1.468), (0.12, 1.484), (-0.12, 1.484)], 0.17, 0.2045, "l_bk", 0.0)
    B.plate(P, K.rrect(-0.18, 0.18, 1.07, 1.25, 0.04, 4), 0.17, 0.2, "l_ch", 0.008)
    B.plate(P, K.rrect(-0.145, 0.145, 1.1, 1.22, 0.03, 4), 0.17, 0.2065, "l_bk", 0.0)
    B.done()
    K.slab("ChangeLip", [(0.16, 1.088), (0.25, 1.1), (0.262, 1.145), (0.255, 1.147), (0.243, 1.108), (0.16, 1.098)], lambda d, v, w: P(w, v, d), -0.15, 0.15, "l_ch")
    for (t, v, s, mk) in (("CHANGE", 1.775, 0.09, "l_ye3"), ("MAYBE", 1.65, 0.07, "l_cr")):
        K.text_mesh("ChangeSay", t, s, lambda a, b, w, v=v: P(a, v + b, 0.1935 + w), 0.0085, mk, bold=0.005)
    K.revolve("ChangeLock", [(0.0, 0.024), (-0.012, 0.024), (-0.016, 0.018), (-0.016, 0.0)], P(0.27, 1.33, 0.178), "z", "l_br", 18)


def price_board():
    """The price list: a framed green board with stuck-on letters, a few gone."""
    W = WF("x", PZ, -1)
    P = back_of(W, 6.4, 2.72)
    K.plate("PriceFrame", K.rrect(-1.2, 1.2, -0.4, 0.4, 0.03, 3), [K.rrect(-1.13, 1.13, -0.33, 0.33, 0.015, 3)], P, 0.0, 0.045, "l_wd")
    B = Batch("PriceFelt")
    B.plate(P, K.rrect(-1.15, 1.15, -0.35, 0.35, 0.01, 2), 0.0, 0.0245, "l_gn", 0.0)
    for k in range(4):
        B.plate(P, [(-0.2, 0.09 - 0.12 * k), (0.42, 0.09 - 0.12 * k), (0.42, 0.096 - 0.12 * k), (-0.2, 0.096 - 0.12 * k)], 0.018, 0.0315, "l_pt", 0.0)
    B.done()
    say_ = lambda t, u, v, s, mk: K.text_mesh("PriceLetters", t, s, lambda a, b, w: P(u + a, v + b, 0.024 + w), 0.009, mk, bold=0.004)
    say_("SUDS-O-MAT", 0.0, 0.235, 0.12, "l_ye3")
    for k, (a, b) in enumerate((("WASH", "25c"), ("DRY", "10c"), ("DRY AGA N", "10c"), ("LOST S CKS", "FREE"))):
        say_(a, -0.64, 0.1 - 0.12 * k, 0.085, "l_cr")
        say_(b, 0.72, 0.1 - 0.12 * k, 0.085, "l_cr")


def wall_clock(a, y, r=0.2):
    W = WF("x", PZ, -1)
    P = back_of(W, a, y)
    c = P(0, 0, 0)
    K.revolve("ClockCase", [(0.0, 0.0), (0.0, r + 0.03), (-0.03, r + 0.035), (-0.05, r + 0.025), (-0.055, r + 0.01), (-0.04, r - 0.004), (-0.04, 0.0)], c, "z", "l_rd", 40)
    B = Batch("ClockFace")
    B.plate(P, circ(0, 0, r - 0.002, 40), 0.03, 0.0465, "l_pa", 0.0)
    for k in range(12):
        t, w = k * _pi / 6, 0.009 if k % 3 == 0 else 0.005
        q = lambda f, s: (f * _s(t) + s * _c(t), f * _c(t) - s * _s(t))
        B.plate(P, [q(r * 0.74, -w), q(r * 0.74, w), q(r * 0.92, w), q(r * 0.92, -w)], 0.04, 0.0535, "l_bk", 0.0)
    for (ang, L, w, d) in ((312, 0.1, 0.009, 0.0605), (42, 0.155, 0.006, 0.0675)):
        t = math.radians(ang)
        q = lambda f, s: (f * _s(t) + s * _c(t), f * _c(t) - s * _s(t))
        B.plate(P, [q(-0.03, -w), q(-0.03, w), q(L * 0.8, w), q(L, 0.0), q(L * 0.8, -w)], d - 0.02, d, "l_bk", 0.0)
    B.done()
    K.revolve("ClockPin", [(-0.04, 0.012), (-0.072, 0.012), (-0.076, 0.0)], c, "z", "l_rd", 14)


def exit_sign():
    W = WF("x", T, 1)
    P = back_of(W, 4.5, 2.73)
    K.loft_rings("ExitCase", [[P(u, v, d) for (u, v) in K.rrect(-0.3 + e, 0.3 - e, -0.11 + e, 0.11 - e, 0.02, 3)] for (d, e) in ((0.0, 0.0), (0.07, 0.0), (0.08, 0.008))], "l_gw2")
    K.text_mesh("ExitLight", "EXIT", 0.17, lambda a, b, w: P(a, b, 0.079 + w), 0.01, "exit", bold=0.008)


def water_heater(x, z):
    o = K.revolve("HeaterTank", [(0.1, 0.0), (0.1, 0.285), (0.115, 0.3), (1.5, 0.3), (1.53, 0.29), (1.55, 0.24), (1.56, 0.0)], (x, 0.0, z), "y", "l_tw", 34)
    K.rust_on(o, "l_tw", 8, 0.5, low=0.12, k=3.4, L=0.5, **L_RUST)
    for y in (0.42, 1.36):
        K.hoop("HeaterBand", [(y, 0.298), (y, 0.307), (y + 0.035, 0.307), (y + 0.035, 0.298)], (x, 0.0, z), "y", "l_st", 34)
    for k in range(3):
        t = 0.4 + 2 * _pi * k / 3
        K.tb("HeaterFoot", (x + 0.2 * _c(t), 0.012, z + 0.2 * _s(t)), (x + 0.2 * _c(t), 0.11, z + 0.2 * _s(t)), 0.022, "l_gm", 10)
    K.sweep_tube("HeaterFlue", [(x, 1.55, z), (x, 3.7, z)], 0.06, "l_sl", 18)
    K.hoop("HeaterCollar", [(3.64, 0.058), (3.64, 0.1), (3.69, 0.11), (3.69, 0.058)], (x, 0.0, z), "y", "l_sl", 20)
    for (s, mk) in ((-0.17, "l_co"), (0.17, "l_co")):
        K.sweep_tube("HeaterPipe", [(x + s, 1.52, z), (x + s, 3.7, z)], 0.016, mk, 12)
        K.revolve("HeaterValve", [(0.0, 0.0), (0.0, 0.034), (0.012, 0.034), (0.012, 0.0)], (x + s, 2.0, z - 0.05), "z", "l_rd" if s < 0 else "l_sky3", 14)
        K.tb("HeaterValve", (x + s, 2.0, z), (x + s, 2.0, z - 0.052), 0.008, "l_br", 8)
    K.rb("HeaterGas", x + 0.28, x + 0.39, 0.3, 0.42, z - 0.06, z + 0.06, 0.012, "l_gm")
    K.revolve("HeaterKnob", [(0.0, 0.034), (0.02, 0.034), (0.026, 0.028), (0.026, 0.0)], (x + 0.388, 0.36, z), "x", "l_rd", 16)


def mop_bucket(x, z):
    y = 0.045
    K.revolve("MopBucket", [(0.05, 0.0), (0.05, 0.125), (0.34, 0.165), (0.345, 0.178), (0.36, 0.178), (0.36, 0.158), (0.07, 0.112), (0.07, 0.0)], (x, 0.0, z), "y", "l_ye3", 28)
    K.revolve("MopWater", [(0.2, 0.0), (0.2, 0.135), (0.212, 0.1365), (0.213, 0.0)], (x, 0.0, z), "y", "l_gw", 24)
    for k in range(4):
        t = _pi / 4 + k * _pi / 2
        K.ball3("MopCaster", (x + 0.1 * _c(t), 0.034, z + 0.1 * _s(t)), 0.022, "l_rb", 12, rings=6)
    K.sweep_tube("MopBail", K.smooth_path([(x - 0.17, 0.335, z), (x - 0.15, 0.25, z + 0.17), (x, 0.22, z + 0.21), (x + 0.15, 0.25, z + 0.17), (x + 0.17, 0.335, z)], 4), 0.005, "l_sl", 8)
    a, b = Vector((x + 0.03, 0.3, z)), Vector((x + 0.3, 1.5, 7.535))
    K.tb("MopStick", tuple(a), tuple(b), 0.013, "l_wlt", 12)
    r = rnd(3)
    for k in range(16):
        t = 2 * _pi * k / 16
        K.sweep_tube("MopString", [(x + 0.03, 0.34, z), (x + 0.03 + 0.05 * _c(t), 0.3, z + 0.05 * _s(t)), (x + 0.09 * _c(t + 0.2), 0.205, z + 0.09 * _s(t + 0.2))], 0.011, "l_cr", 6, r1=0.006)


def fuse_box(a, y):
    W = WF("x", PZ + T, 1)
    P = back_of(W, a, y)
    K.loft_rings("FuseBox", [[P(u, v, d) for (u, v) in K.rrect(-0.22 + e, 0.22 - e, -0.32 + e, 0.32 - e, 0.015, 3)] for (d, e) in ((0.0, 0.0), (0.1, 0.0), (0.108, 0.006), (0.108, 0.025), (0.085, 0.025))], "l_gw")
    B = Batch("Breaker")
    for k in range(6):
        for s in (-1, 1):
            B.plate(P, [(s * 0.07 - 0.05, -0.2 + k * 0.075), (s * 0.07 + 0.05, -0.2 + k * 0.075), (s * 0.07 + 0.05, -0.145 + k * 0.075), (s * 0.07 - 0.05, -0.145 + k * 0.075)], 0.08, 0.1, "l_gm", 0.004)
            o = 0.018 if (k * 5 + s) % 4 else -0.018
            B.plate(P, [(s * 0.07 + o - 0.012, -0.185 + k * 0.075), (s * 0.07 + o + 0.012, -0.185 + k * 0.075), (s * 0.07 + o + 0.012, -0.16 + k * 0.075), (s * 0.07 + o - 0.012, -0.16 + k * 0.075)], 0.095, 0.1135, "l_cr", 0.002)
    B.done()
    with K.sub(P(0.22, 0.0, 0.1), yaw=-115):      # its door standing open
        K.rb("FuseDoor", 0.0, 0.43, -0.315, 0.315, -0.006, 0.006, 0.003, "l_gw")
    for u in (-0.1, 0.06):
        K.sweep_tube("FuseConduit", [P(u, 0.31, 0.05), P(u, 3.69 - y, 0.05)], 0.016, "l_st", 10)


def slop_sink(W, a, y=0.62):
    """A steel mop sink on brackets, with its taps and trap."""
    P = back_of(W, a, 0.0)
    R = lambda e, v: [P(u, v, 0.21 + w) for (u, w) in K.rrect(-0.28 + e, 0.28 - e, -0.195 + e, 0.195 - e, 0.05, 5)]
    K.loft_rings("SinkBowl", [R(0.05, y - 0.02), R(0.02, y), R(0.008, y + 0.22), R(-0.012, y + 0.23), R(-0.012, y + 0.245), R(0.02, y + 0.245), R(0.03, y + 0.22), R(0.05, y + 0.03), R(0.09, y + 0.015)], "l_sl")
    K.sweep_tube("SinkTrap", K.smooth_path([P(0, y, 0.21), P(0, y - 0.16, 0.21), P(0, y - 0.24, 0.17), P(0, y - 0.22, 0.1), P(0, y - 0.18, 0.02)], 5), 0.022, "l_ch", 14)
    for u in (-0.2, 0.2):
        K.slab("SinkArm", [(0.0, y - 0.2), (0.02, y - 0.2), (0.36, y - 0.03), (0.36, y - 0.005), (0.0, y - 0.005)], lambda d, v, w, u=u: P(u + w, v, d), -0.01, 0.01, "l_gm")
    K.sweep_tube("SinkTap", K.smooth_path([P(0, y + 0.45, 0.0), P(0, y + 0.45, 0.1), P(0, y + 0.47, 0.17), P(0, y + 0.42, 0.21)], 5), 0.013, "l_br", 12)
    for u, mk in ((-0.09, "l_rd"), (0.09, "l_sky3")):
        K.tb("SinkTap", P(u, y + 0.45, 0.0), P(u, y + 0.45, 0.07), 0.012, "l_br", 12)
        K.tb("SinkKnob", P(u, y + 0.45, 0.065), P(u, y + 0.45, 0.085), 0.026, mk, 14)
    K.tb("SinkTap", P(-0.09, y + 0.45, 0.04), P(0.09, y + 0.45, 0.04), 0.01, "l_br", 10)


def shelf_row(W, a, y, w):
    """A board on brackets with the shop's bottles."""
    P = back_of(W, a, y)
    K.rb("ShelfBoard", *_span(P(-w / 2, 0.0, 0.002), P(w / 2, 0.028, 0.2)), 0.005, "l_wd")
    for u in (-w / 2 + 0.12, w / 2 - 0.12):
        K.slab("ShelfArm", [(0.0, -0.16), (0.018, -0.16), (0.17, -0.02), (0.17, 0.0), (0.0, 0.0)], lambda d, v, q, u=u: P(u + q, v, d), -0.008, 0.008, "l_gm")
    r = rnd(int(a * 9 + y))
    u = -w / 2 + 0.07
    while u < w / 2 - 0.08:
        mk, h = r.choice(("l_gn", "l_rd", "l_sky3", "l_tw", "l_ye3", "l_or")), r.uniform(0.15, 0.22)
        if r.random() < 0.75:
            c = P(u, 0.027, 0.1)
            K.revolve("Bottle", [(0.0, 0.0), (0.0, 0.036), (h * 0.66, 0.036), (h * 0.82, 0.014), (h * 0.9, 0.014), (h * 0.9, 0.018), (h, 0.018), (h, 0.0)], c, "y", mk, 16)
            K.hoop("BottleLabel", [(h * 0.2, 0.034), (h * 0.2, 0.0425), (h * 0.5, 0.0425), (h * 0.5, 0.034)], c, "y", "l_cr", 16)
        u += r.uniform(0.09, 0.17)


def _span(p, q):
    return [v for i in range(3) for v in sorted((p[i], q[i]))]


def wall_cabinets():
    """Four cupboard doors over A's kitchen counter, one hanging open on empty shelves."""
    W = WF("z", AX, -1)
    z0, z1, y0, y1 = 0.8, 3.2, 6.05, 6.75      # over head height: the first ones had no collision either
    t = 0.02
    for (a, b, p, q) in ((z0, z1, y0, y0 + t), (z0, z1, y1 - t, y1), (z0, z0 + t, y0, y1), (z1 - t, z1, y0, y1), (1.4 - t / 2, 1.4 + t / 2, y0, y1), (2.0 - t / 2, 2.0 + t / 2, y0, y1), (2.6 - t / 2, 2.6 + t / 2, y0, y1), (z0, z1, 6.39, 6.405)):
        K.rb("CupboardBox", *_span(W.P(a, p, 0.0), W.P(b, q, 0.3 if p != 6.39 else 0.26)), 0.004, "l_pt")
    run("CupboardTop", W, z0 - 0.02, z1 + 0.02, [(0.0, y1 - 0.004), (0.318, y1 - 0.004), (0.335, y1 + 0.012), (0.345, y1 + 0.035), (0.0, y1 + 0.035)], "l_ptl")
    for k in range(4):
        a = z0 + 0.6 * k + 0.004
        hinge, yaw = W.P(a, 0.0, 0.301), 0.0
        with K.sub((AX - 0.301, 0.0, a), yaw=(-90 - (68 if k == 2 else 0))):     # the leaf runs along local x from its hinge, its face to +z
            G = lambda u, v, w: (u, v, w)
            o = K.plate("CupboardDoor", [(0.0, y0 + 0.004), (0.592, y0 + 0.004), (0.592, y1 - 0.008), (0.0, y1 - 0.008)], [[(0.07, y0 + 0.075), (0.522, y0 + 0.075), (0.522, y1 - 0.08), (0.07, y1 - 0.08)]], G, 0.0, 0.02, "l_ptl")
            K.plate("CupboardPanel", [(0.065, y0 + 0.07), (0.527, y0 + 0.07), (0.527, y1 - 0.075), (0.065, y1 - 0.075)], [], G, 0.008, 0.0135, "l_pt")
            K.ball3("CupboardKnob", (0.555 if k % 2 == 0 else 0.037, y0 + 0.09, 0.033), 0.016, "l_br", 12, rings=6)
            K.tb("CupboardKnob", (0.555 if k % 2 == 0 else 0.037, y0 + 0.09, 0.018), (0.555 if k % 2 == 0 else 0.037, y0 + 0.09, 0.03), 0.006, "l_br", 8)
    for (a, mk) in ((2.15, "l_rd"), (2.32, "l_ye3"), (2.45, "l_sky3")):
        c = W.P(a, y0 + t - 0.001, 0.15)
        K.revolve("Tin", [(0.0, 0.0), (0.0, 0.04), (0.115, 0.04), (0.115, 0.035), (0.11, 0.035), (0.11, 0.0)], c, "y", mk, 18)


def picture(W, a, y, w, h, kind, tilt=0.0, d=0.018):
    R_ = math.radians(tilt)
    P0 = back_of(W, a, y, d)
    P = lambda u, v, d: P0(u * _c(R_) - v * _s(R_), u * _s(R_) + v * _c(R_), d)
    K.plate("PictureFrame", K.rrect(-w / 2, w / 2, -h / 2, h / 2, 0.01, 2), [K.rrect(-w / 2 + 0.05, w / 2 - 0.05, -h / 2 + 0.05, h / 2 - 0.05, 0.004, 2)], P, 0.0, 0.035, "l_br" if kind == "ship" else "l_wdk")
    B = Batch("Picture")
    W2, H2 = w / 2 - 0.045, h / 2 - 0.045
    R = lambda u0, u1, v0, v1: [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    B.plate(P, R(-W2 - 0.007, W2 + 0.007, -H2 - 0.007, H2 + 0.007), 0.0, 0.0125, "l_sky2" if kind == "ship" else "l_cr", 0.0)
    if kind == "ship":
        B.plate(P, R(-W2, W2, -H2, -H2 * 0.35), 0.01, 0.0185, "l_sky3", 0.0)
        B.plate(P, [(-0.15, -0.06), (-0.11, -0.12), (0.11, -0.12), (0.17, -0.06)], 0.01, 0.0245, "l_rdk", 0.0)
        B.plate(P, [(-0.005, -0.06), (0.005, -0.06), (0.005, 0.16), (-0.005, 0.16)], 0.01, 0.0245, "l_wdk", 0.0)
        B.plate(P, [(0.015, -0.04), (0.13, -0.04), (0.015, 0.14)], 0.01, 0.0245, "l_tw", 0.0)
        B.plate(P, [(-0.015, -0.03), (-0.015, 0.11), (-0.11, -0.03)], 0.01, 0.0245, "l_tw", 0.0)
    else:       # a duck in a bathtub
        B.plate(P, R(-W2, W2, -H2, -H2 * 0.5), 0.01, 0.0185, "l_sky", 0.0)
        B.plate(P, [(0.11 * _c(q) - 0.01, 0.07 * _s(q) - 0.07) for q in [2 * _pi * k / 18 for k in range(18)]], 0.01, 0.0245, "l_ye3", 0.0)
        B.plate(P, circ(0.07, 0.04, 0.055, 18), 0.01, 0.0305, "l_ye3", 0.0)
        B.plate(P, [(0.115, 0.055), (0.115, 0.025), (0.165, 0.035)], 0.01, 0.0245, "l_or", 0.0)
        B.plate(P, circ(0.085, 0.055, 0.009, 8), 0.02, 0.0365, "l_bk", 0.0)
    B.done()


def mailboxes(W, a, y):
    P = back_of(W, a, y)
    K.loft_rings("MailCase", [[P(u, v, d) for (u, v) in K.rrect(-0.6 + e, 0.6 - e, -0.25 + e, 0.25 - e, 0.012, 2)] for (d, e) in ((0.0, 0.0), (0.085, 0.0), (0.092, 0.006))], "l_br")
    B = Batch("MailDoor")
    for k in range(4):
        u = -0.435 + 0.29 * k
        B.plate(P, [(u - 0.132, -0.215), (u + 0.132, -0.215), (u + 0.132, 0.215), (u - 0.132, 0.215)], 0.085, 0.1, "l_ca" if k != 1 else "l_br", 0.004)
        B.plate(P, [(u - 0.09, 0.1), (u + 0.09, 0.1), (u + 0.09, 0.118), (u - 0.09, 0.118)], 0.095, 0.1065, "l_bk", 0.0)
        B.plate(P, [(u - 0.07, 0.14), (u + 0.07, 0.14), (u + 0.07, 0.18), (u - 0.07, 0.18)], 0.095, 0.108, "l_pa", 0.0)
        B.plate(P, circ(u + 0.095, -0.05, 0.013, 8), 0.095, 0.11, "l_ch", 0.0)
    B.done()
    for (k, nm) in enumerate(("1 A", "1 B", "2 A", "2 B")):
        K.text_mesh("MailName", nm, 0.026, lambda p, q, w, k=k: P(-0.435 + 0.29 * k + p, 0.16 + q, 0.1075 + w), 0.0085, "l_bk", bold=0.002)
    K.rb("MailLetter", *_span(P(0.08, 0.107, 0.07), P(0.2, 0.1113, 0.17)), 0.002, "l_pa")


def rug(x0, x1, z0, z1, y, keys, seed):
    """A flat woven rug: a border, a chain of diamonds, a fringe at its ends."""
    F = lambda u, v, w: (u, y + w, v)
    a, b, c = keys
    B = Batch("Rug")
    B.plate(F, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], 0.0, 0.009, a, 0.004)
    e = 0.09
    lo = (x1 - x0) > (z1 - z0)
    L0, L1, M0, M1 = (x0, x1, z0, z1) if lo else (z0, z1, x0, x1)
    G = F if lo else (lambda u, v, w: F(v, u, w))
    n = max(2, round((L1 - L0 - 2 * e) / (M1 - M0 - 2 * e) * 1.6))
    s = (L1 - L0 - 2 * e) / n
    m, h = (M0 + M1) / 2, (M1 - M0) / 2 - e
    for k in range(n):
        u = L0 + e + s * (k + 0.5)
        B.plate(G, [(u - s / 2, m), (u, m - h), (u + s / 2, m), (u, m + h)], 0.008, 0.0155, b, 0.0)
        B.plate(G, [(u - s / 4, m), (u, m - h / 2), (u + s / 4, m), (u, m + h / 2)], 0.008, 0.022, c, 0.0)
    for v in (M0 + 0.03, M1 - 0.05):
        B.plate(G, [(L0 + 0.02, v), (L1 - 0.02, v), (L1 - 0.02, v + 0.02), (L0 + 0.02, v + 0.02)], 0.008, 0.0155, c, 0.0)
    r = rnd(seed)
    k = int((M1 - M0) / 0.08)
    for (end, sg) in ((L0, -1), (L1, 1)):
        for i in range(k):
            v = M0 + (M1 - M0) * (i + 0.5) / k
            if r.random() < 0.9:
                q = r.uniform(-0.01, 0.01)
                B.plate(G, [(end + sg * 0.0005, v - 0.01), (end + sg * 0.055, v + q - 0.006), (end + sg * 0.055, v + q + 0.006), (end + sg * 0.0005, v + 0.01)], 0.0, 0.0065, c, 0.0)
    B.done()


def sheet(x, y, z, yaw, seed, mk="l_pa", w=0.105, h=0.148):
    """A sheet of paper on the floor, its corners up."""
    r = rnd(seed)
    k0, k1 = r.uniform(0.0, 0.035), r.uniform(0.005, 0.045)
    with K.sub((x, y, z), yaw=yaw):
        rows = [[(w * u, 0.006 + k0 * max(0.0, u + v - 0.9) + k1 * max(0.0, -u + v * 0.6 - 0.8), h * v) for u in (-1, -0.33, 0.33, 1)] for v in (-1, -0.33, 0.33, 1)]
        o = K.obj_from("Paper", K.skin(rows, closed=False), [mk], 80)
        K.thicken(o, 0.004)


def stair_flight():
    """Painted steps with worn wooden treads and brass nosings, over the same smooth ramp."""
    n, l0, l1 = 20, SL[0], SL[1]
    B = Batch("StairTread")
    for i in range(n):
        a, b = SX0 + (SX1 - SX0) * i / n, SX0 + (SX1 - SX0) * (i + 1) / n
        top = 4.0 * (i + 0.5) / n
        box("StairStep", b + (0.015 if i == n - 1 else 0.0), a, 0.0, top - 0.03, l0, l1 - 0.001, "l_cr", collide=False)
        B.plate(lambda u, v, w: (u, top + w, v), [(b + 0.008, l0 + 0.011), (a + 0.028, l0 + 0.011), (a + 0.028, l1 - 0.015), (b + 0.008, l1 - 0.015)], -0.032, 0.006, "l_wd" if i % 5 else "l_ca", 0.01)
        B.plate(lambda u, v, w: (u, top + w, v), [(a - 0.03, l0 + 0.05), (a + 0.016, l0 + 0.05), (a + 0.016, l1 - 0.06), (a - 0.03, l1 - 0.06)], 0.0, 0.0135, "l_br", 0.003)
    B.done()
    # the handrail on its brackets along the back wall
    W = WF("x", Z1 - T, -1)
    P = [W.P(SX0 + 0.15, 1.0, 0.0), W.P(SX0 + 0.15, 0.95, 0.075), W.P(SX0, 0.98, 0.085), W.P(SX1 + 0.3, 4.74, 0.085), W.P(SX1, 4.95, 0.085), W.P(SX1 - 0.15, 4.97, 0.07), W.P(SX1 - 0.15, 4.97, 0.0)]
    K.sweep_tube("StairHandrail", K.smooth_path(P[:3], 4) + K.smooth_path(P[3:], 4), 0.024, "l_wdk", 14)
    for k in range(4):
        x = SX0 - 0.5 - 1.3 * k
        y = 0.98 + (SX0 - x) * 0.8 - 0.01
        K.sweep_tube("RailBracket", K.smooth_path([W.P(x, y - 0.1, 0.0), W.P(x, y - 0.1, 0.05), W.P(x, y - 0.02, 0.085)], 4), 0.008, "l_br", 8)
        K.tb("RailBracket", W.P(x, y - 0.1, 0.0), W.P(x, y - 0.1, 0.025), 0.026, "l_br", 14)


def landing_rail():
    """Turned balusters and newels round the stair hole."""
    z = SL[0] - 0.05
    x0, x1 = STAIR_HOLE[0], STAIR_HOLE[1] + 0.05
    for (x, zz) in ((x0 + 0.05, z), (x1, z), (x1, SL[1] - 0.06)):
        K.rb("Newel", x - 0.04, x + 0.04, 4.0, 4.93, zz - 0.04, zz + 0.04, 0.008, "l_gn")
        K.revolve("NewelCap", [(4.925, 0.0), (4.925, 0.055), (4.94, 0.058), (4.95, 0.05), (4.97, 0.042), (4.99, 0.02), (4.995, 0.0)], (x, 0.0, zz), "y", "l_wdk", 18)
    K.loft_rings("LandingRail", [[(x, 4.87 + v, z + u) for (u, v) in K.rrect(-0.032, 0.032, -0.022, 0.022, 0.018, 3)] for x in (x0 + 0.09, x1 - 0.04)], "l_wdk")
    K.loft_rings("LandingRail", [[(x1 + u, 4.87 + v, q) for (u, v) in K.rrect(-0.032, 0.032, -0.022, 0.022, 0.018, 3)] for q in (z + 0.04, SL[1] - 0.1)], "l_wdk")
    prof = [(4.0, 0.02), (4.2, 0.014), (4.42, 0.023), (4.68, 0.013), (4.855, 0.018)]
    n = 20
    for k in range(1, n):
        if k in (8, 14):        # kicked out
            continue
        K.revolve("Baluster", [(prof[0][0], 0.0)] + prof + [(prof[-1][0], 0.0)], (x0 + (x1 - x0) * k / n, 0.0, z), "y", "l_cr", 6)
    for k in range(1, 5):
        K.revolve("Baluster", [(prof[0][0], 0.0)] + prof + [(prof[-1][0], 0.0)], (x1, 0.0, z + (SL[1] - 0.06 - z) * k / 5), "y", "l_cr", 6)


def roof_bits():
    for k, (x, z, h) in enumerate(((2.0, 2.0, 0.3), (4.4, 6.0, 0.34), (7.4, 9.4, 0.3), (1.6, 9.0, 0.28))):
        o = K.revolve("VentPipe", [(0.0, 0.16), (0.012, 0.15), (0.05, 0.1), (0.06, 0.082), (h, 0.082), (h, 0.07), (h - 0.1, 0.07), (h - 0.1, 0.0)], (x, 8.0, z), "y", "l_st", 22)
        for q in range(3):
            t = 2 * _pi * q / 3
            K.tb("VentStay", (x + 0.076 * _c(t), 8.0 + h - 0.04, z + 0.076 * _s(t)), (x + 0.076 * _c(t), 8.0 + h + 0.035, z + 0.076 * _s(t)), 0.006, "l_st", 6)
        K.revolve("VentCap", [(h + 0.025, 0.0), (h + 0.025, 0.14), (h + 0.02, 0.15), (h + 0.03, 0.15), (h + 0.075, 0.02), (h + 0.08, 0.0)], (x, 8.0, z), "y", "l_st", 24)
    for (x, z) in ((0.8, 0.8), (8.2, 10.2), (0.8, 10.2)):
        K.revolve("RoofDrain", [(0.0, 0.17), (0.02, 0.16), (0.022, 0.12), (0.012, 0.1), (0.012, 0.0)], (x, 8.0, z), "y", "l_gm", 24)
        for q in range(6):
            t = _pi * q / 3
            K.sweep_tube("DrainCage", [(x + 0.1 * _c(t), 8.01, z + 0.1 * _s(t)), (x + 0.085 * _c(t), 8.07, z + 0.085 * _s(t)), (x, 8.1, z)], 0.006, "l_gm", 6)
    B = Batch("RoofSeam")       # laps of the felt
    for z in (2.4, 3.5, 4.6, 5.7, 6.8, 8.9, 10.0):
        B.plate(lambda u, v, w: (u, 8.0 + w, v), [(0.31, z), (8.69, z + 0.02), (8.69, z + 0.12), (0.31, z + 0.1)], 0.0, 0.009, "l_gm", 0.0)
    B.done()
    for x in (2.6, 6.2):
        K.sweep_tube("LinePost", [(x, 8.0, 7.6), (x, 8.44, 7.6)], 0.025, "l_st", 12)
        K.revolve("LineFoot", [(0.0, 0.1), (0.015, 0.09), (0.03, 0.03), (0.03, 0.0)], (x, 8.0, 7.6), "y", "l_st", 18)
        K.tb("LineArm", (x, 8.43, 7.5), (x, 8.43, 7.7), 0.014, "l_st", 10)
    sag = lambda x: 8.428 - 0.03 * _s(_pi * (x - 2.6) / 3.6)
    K.sweep_tube("ClothesLine", [(2.6 + 3.6 * k / 12, sag(2.6 + 3.6 * k / 12), 7.6) for k in range(13)], 0.005, "l_cr", 6)
    for k, (x, w, mk) in enumerate(((3.3, 0.18, "l_rd"), (4.25, 0.22, "l_ye3"), (5.3, 0.17, "l_sky3"))):
        K.cloth("RagCloth", lambda v, x=x, w=w: x - w * (1 - 0.1 * v), lambda v, x=x, w=w: x + w * (1 - 0.06 * v), lambda u: sag(u) + 0.006, 0.31, 7.6, mk, 60 + k, nx=9, ny=4, amp=0.022)
        for s in (-1, 1):
            K.rb("LinePeg", x + s * w * 0.8 - 0.008, x + s * w * 0.8 + 0.008, sag(x) - 0.035, sag(x) + 0.03, 7.585, 7.615, 0.003, "l_wlt")
    for (x, mk) in ((4.72, "l_tw"), (4.86, "l_rd")):
        sock(lambda u, v, w, x=x: (x + u * 0.7, sag(x) + 0.006 + v, 7.592 + w), mk, 0.9, "l_rd" if mk == "l_tw" else "l_tw")


def ivy(W, a, y0, height, seed, spread=0.4, d=0.036):
    """Ivy: stems wandering up the wall, folded leaves shingled along them."""
    r = rnd(seed)
    s = SIDE[(W.axis, W.out)]
    want = tuple(Vector(W.P(0, 0, 1)) - Vector(W.P(0, 0, 0)))
    B = Batch("IvyLeaf", 80)
    for q in range(3):
        x, y, path = a + r.uniform(-0.25, 0.25), y0, []
        top = y0 + height * r.uniform(0.45, 1.0)
        while y < top:
            path.append((x, y))
            x = max(a - spread, min(a + spread, x + r.uniform(-0.17, 0.17)))
            y += r.uniform(0.16, 0.26)
        pts = [W.P(u, v, d + 0.004 * q) for (u, v) in path]
        K.sweep_tube("IvyStem", pts, 0.013, "l_wdk", 6, r1=0.005)
        for (p, e) in zip(path, path[1:]):
            for k in range(3):
                f = r.random()
                u, v = p[0] + (e[0] - p[0]) * f + r.uniform(-0.045, 0.045), p[1] + (e[1] - p[1]) * f + r.uniform(-0.05, 0.05)
                ivy.n = getattr(ivy, "n", 0) + 1
                z, t = 0.046 + 0.0064 * (ivy.n % 6), r.uniform(-0.9, 0.9) - _pi / 2
                di, sd = (_c(t), _s(t)), (-_s(t), _c(t))
                L = r.uniform(0.05, 0.085)
                pt = lambda l, w, h: W.P(u + di[0] * l + sd[0] * w, v + di[1] * l + sd[1] * w, z + h)
                mk = r.choice(("leaf", "leaf", "leaf_lt", "l_gn"))
                base, tip = pt(-L * 0.5, 0, 0.0), pt(L, 0, 0.022)
                for g in (-1, 1):
                    B.face([base, pt(-L * 0.35, g * L * 0.62, 0.012), pt(L * 0.3, g * L * 0.5, 0.02), tip], mk, want)
    B.done()


def floor_litter():
    r = rnd(7701)
    laid = []
    keys = ("l_rd", "l_sky3", "l_ye3", "l_gn", "l_or", "l_pk")
    for p in range(22):
        x, z, yaw = r.uniform(0.7, 7.6), r.uniform(0.7, 6.3), r.uniform(0, 360)
        if not clear_of(SPOTS, x, 0.0, z) or 0.9 < x < 3.5 and 2.5 < z < 5.3 or 4.0 < x < 6.8 and 0.7 < z < 3.9 or x < 2.0 and z < 2.2:
            continue
        k = p % 4
        if any(math.hypot(x - q[0], z - q[1]) < 0.36 for q in laid):
            continue
        laid.append((x, z))
        if k == 0:
            dropped(x, 0.0205, z, r.uniform(0.17, 0.26), r.uniform(0.12, 0.18), yaw, r.choice(keys), p)
        elif k == 1:
            with K.sub((x, 0.0205, z), yaw=yaw):
                sock(lambda u, v, w: (u, w, -v - 0.13), r.choice(keys), 0.9, "l_tw")
        else:
            sheet(x, 0.0205, z, yaw, p)
    r = rnd(7801)
    for p in range(22):
        x, z, yaw = r.uniform(0.6, 8.4), r.uniform(0.6, 9.1), r.uniform(0, 360)
        bad = (1.0 < x < 3.4 and 2.6 < z < 5.0) or (x > 6.3 and z < 2.7) or (0.4 < x < 1.6 and 4.8 < z < 7.1) or (5.0 < x < 7.8 and 2.4 < z < 4.6) or abs(z - PZ - 0.15) < 0.4 or abs(x - AX - 0.15) < 0.4 or (7.6 < z < 9.4 and 2.0 < x < 7.5)
        if clear_of(SPOTS, x, 4.0, z) and not bad:
            sheet(x, 4.0, z, yaw, 40 + p, r.choice(("l_pa", "l_pa", "l_ye2")))
