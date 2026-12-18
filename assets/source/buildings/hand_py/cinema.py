# THE RIALTO, the hand-shaped parts (run from blockout_py/cinema_detail.py after bldkit.py): a 1920s
# brick picture house with a 1930s front: oxblood and black glass tile at street level, cream glazed
# terracotta reeds and two patina green columns over it, a tin-roofed marquee with a milk glass letter
# board; plain brick sides with painted ads, blind arches and tie-rod stars. Inside: a walnut and
# gold fan wallpaper lobby, a night sky auditorium with pleated drapes, a torn screen.
# Same collision as before. World coordinates, meters.
COLORS.update(roles({
    "c_tc": "wall_cream", "c_tc2": "stone", "c_tc3": "plaster_white", "c_gr": "patina", "c_gr2": "bronze", "c_gr3": "patina_lt",
    "c_ox": "maroon", "c_ox2": "red_dk", "c_bk": "black", "c_rd": "red", "c_ch": "steel_lt", "c_st": "steel", "c_sd": "steel_dk", "c_gm": "gunmetal",
    "c_br": "brass", "c_bz": "copper", "c_am": "amber", "c_milk": "plaster_white", "c_pa": "paper", "c_nv": "navy", "c_dn": "denim", "c_or": "orange",
    "c_bk1": "brick", "c_bk2": "brick_dk", "c_mo": "mortar", "c_wd": "wood_dk", "c_wl": "wood", "c_wt": "wood_lt", "c_cd": "concrete_dk", "c_cc": "concrete",
    "c_gl": "glass_paint", "c_plum": "purple", "c_sky": "sky", "c_iv": "trim_white", "c_dust": "stone_dk", "c_soil": "soil", "c_pk": "pink", "c_tar": "roof"}))
EMIT.update(roles({"c_glow": "bulb"}))
EMIT_STRENGTH.update({"c_glow": 0.55})
_c, _s, _pi = math.cos, math.sin, math.pi
C_RUST = {"stain": "hstain", "rust": "hrust"}


def c_rt(W):
    """Which way along a the reader's right lies, for someone looking at face W."""
    return W.out if W.axis == "x" else -W.out


def c_on(W, a, y=0.0, d=0.0):
    """place(u, v, w) on face W about (a, y), u towards the reader's right (text reads true)."""
    k = c_rt(W)
    return lambda u, v, w: W.P(a + k * u, y + v, d + w)


def c_text(base, W, s, a, y, size, mk, d=0.0, t=0.009, bold=0.0, res=1):
    return H.text_mesh(base, s, size, c_on(W, a, y, d), t, mk, bold=bold, res=res)


def c_blocks(base, W, a0, a1, y0, y1, holes, bw, bh, seed, pick, gone=0.04, broken=0.1, t=0.03, g=0.008, bond=True, missing=None, bevel=0.006, glue="hmastic"):
    """Glazed blocks or tiles on face W, set in running bond: some gone (the brick and its glue
    show), some with a corner broken off."""
    r = rnd(seed)
    B, M = Batch(base), Batch("Mastic")
    ny = max(1, round((y1 - y0) / bh))
    na = max(1, round((a1 - a0) / bw))
    w = (a1 - a0) / na
    for j in range(ny):
        Y0, Y1 = y0 + (y1 - y0) * j / ny + g / 2, y0 + (y1 - y0) * (j + 1) / ny - g / 2
        off = w / 2 if bond and j % 2 else 0.0
        for i in range(na + (1 if off else 0)):
            A0, A1 = max(a0, a0 + w * i - off) + g / 2, min(a1, a0 + w * (i + 1) - off) - g / 2
            if A1 - A0 < 0.03:
                continue
            ca, cy = (A0 + A1) / 2, (Y0 + Y1) / 2
            q, q2, mk = r.random(), r.random(), pick(ca, cy, r)
            if q < gone or (missing and missing(ca, cy)):
                if glue and q2 < 0.8 and not any(h[0] - 0.08 < ca < h[1] + 0.08 and h[2] - 0.08 < cy < h[3] + 0.08 for h in holes):
                    s = min(A1 - A0, Y1 - Y0) * 0.24
                    M.plate(W.P, [(ca + s * _c(k * 0.785 + q2), cy + s * 0.8 * _s(k * 0.785 + q2)) for k in range(8)], 0.0, 0.011, glue, 0.004)
                continue
            for (x0, x1, v0, v1) in rect_minus(A0, A1, Y0, Y1, holes):
                if x1 - x0 < 0.025 or v1 - v0 < 0.025:
                    continue
                P_ = [(x0, v0), (x1, v0), (x1, v1), (x0, v1)]
                if q > 1 - broken:
                    k = r.randrange(4)
                    cx, cv = P_[k]
                    sx, sv = (1 if cx == x0 else -1), (1 if cv == v0 else -1)
                    u, v = r.uniform(0.15, 0.5) * (x1 - x0), r.uniform(0.25, 0.7) * (v1 - v0)
                    a, b = (cx + sx * u, cv), (cx, cv + sv * v)
                    P_[k:k + 1] = [b, a] if k in (0, 2) else [a, b]
                B.plate(W.P, P_, 0.0, t, mk, bevel)
    M.done()
    return B.done()


def c_run(base, W, prof, a0, a1, n, mk, seed=0, level=None, g=0.006, sharp=35.0, L=0.16):
    """A molding: the closed section prof [(y, d)] run along face W in n jointed lengths."""
    out = []
    prof = [(y, d if d else -0.008) for (y, d) in prof]      # its back lies in the wall, not flush with it
    for i in range(n):
        u, v = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n - (g if i < n - 1 else 0.0)
        o = H.loft_rings(base, [[W.P(a, y, d) for (y, d) in prof] for a in (u, v)], mk, sharp=sharp)
        if level is not None:
            H.rust_on(o, mk, seed + i, level, k=2.6, L=L, **C_RUST)
        out.append(o)
    return out


def c_film(base, W, f, a0, a1, y0, y1, d, mk, L=0.13):
    """Paint on a wall: a film d off face W wherever f(a, y) > 0, with crisp torn edges."""
    nx, ny = max(1, round((a1 - a0) / L)), max(1, round((y1 - y0) / L))
    bm = bmesh.new()
    V = [[bm.verts.new(g2b(W.P(a0 + (a1 - a0) * i / nx, y0 + (y1 - y0) * j / ny, d))) for i in range(nx + 1)] for j in range(ny + 1)]
    for j in range(ny):
        for i in range(nx):
            q = [V[j][i], V[j + 1][i], V[j + 1][i + 1], V[j][i + 1]]
            for t in (((0, 1, 2), (0, 2, 3)) if (i + j) % 2 else ((0, 1, 3), (1, 2, 3))):
                bm.faces.new([q[k] for k in t])
    n = Vector(W.P(0, 0, 1)) - Vector(W.P(0, 0, 0))
    n = Vector((n.x, -n.z, n.y))
    bm.normal_update()
    for q in bm.faces:
        if q.normal.dot(n) < 0:
            q.normal_flip()
    bm.normal_update()
    g = lambda p, *_n: f(p.x if W.axis == "x" else p.z, p.y)
    H.isocut(bm, g, lambda *a: True)
    bmesh.ops.delete(bm, geom=[q for q in bm.faces if g(b2g(q.calc_center_median())) <= 0], context="FACES")
    bmesh.ops.dissolve_limit(bm, angle_limit=0.01, verts=bm.verts[:], edges=bm.edges[:])
    bmesh.ops.triangulate(bm, faces=[q for q in bm.faces if len(q.verts) > 4], ngon_method="EAR_CLIP")
    if not bm.faces:
        bm.free()
        return None
    return H.obj_from(base, bm, [mk], 60)


def c_worn(seed, a0, a1, y0, y1, level=0.3, edge=0.12):
    """f for c_film: a rectangle of paint with frayed edges and worn patches."""
    def f(a, y):
        e = min(a - a0, a1 - a, y - y0, y1 - y)
        q = (a, y, seed * 1.7)
        return min(e - 0.03 - edge * max(0.0, H.N3(q, 1.9)), level + 0.1 - H.N3(q, 1.1, seed) - 0.35 * H.N3(q, 4.5, 2))
    return f


def c_bulb(base, p, n, r, live, cup="c_ch"):
    """A screw-in lamp on a little spun cup: p on the surface, n the axis it points along ('x', 'y',
    'z' with a sign). Returns the glass's middle."""
    ax, sg = n[-1], (-1 if n[0] == "-" else 1)
    H.revolve(base + "Cup", [(sg * h, q) for (h, q) in ((-0.004, r * 1.5), (0.01, r * 1.5), (0.02, r * 0.95), (0.012, 0.0))], p, ax, cup, 8)
    H.revolve(base, [(sg * h, q * r) for (h, q) in ((0.008, 0.0), (0.008, 0.52), (0.02, 0.6), (0.02 + r * 0.7, 0.98), (0.02 + r * 1.35, 0.92), (0.02 + r * 1.9, 0.5), (0.02 + r * 2.05, 0.0))], p, ax, "lit" if live else "bulb_dead", 8)
    k = "xyz".index(ax)
    return tuple(q + (sg * (0.02 + r) if i == k else 0.0) for i, q in enumerate(p))


def c_star(W, a, y, r=0.17):
    """A cast iron star: the plate of a tie rod that holds the old walls together."""
    B = Batch("TieStar", sharp=20)
    P_ = [(a + (r if k % 2 == 0 else r * 0.45) * _s(_pi * k / 5), y + (r if k % 2 == 0 else r * 0.45) * _c(_pi * k / 5)) for k in range(10)]
    n = Vector(W.P(0, 0, 1)) - Vector(W.P(0, 0, 0))
    for k in range(10):
        p, q = P_[k], P_[(k + 1) % 10]
        B.face([W.P(p[0], p[1], 0.02), W.P(q[0], q[1], 0.02), W.P(a, y, 0.06)], "c_gm", n)
        m = Vector(W.P((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, 0)) - Vector(W.P(a, y, 0))
        B.face([W.P(p[0], p[1], 0.0), W.P(q[0], q[1], 0.0), W.P(q[0], q[1], 0.02), W.P(p[0], p[1], 0.02)], "c_gm", m)
    B.done()
    H.tb("TieNut", W.P(a, y, 0.045), W.P(a, y, 0.085), 0.03, "c_sd", 6)


# ------------------------------------------------------------------------------------ posters
def c_ell(cx, cy, rx, ry, n=20, a0=0.0, a1=2 * _pi):
    full = a1 - a0 > 6.2
    return [(cx + rx * _c(a0 + (a1 - a0) * k / n), cy + ry * _s(a0 + (a1 - a0) * k / n)) for k in range(n if full else n + 1)]


def c_poster(W, ac, y0, w, h, art, d=0.0, lamp=False, seed=0):
    """A glazed poster case, its art cut from paper; ac its middle. art: which picture is showing."""
    r = rnd(seed + 77)
    P_ = c_on(W, ac, y0, d)
    R = lambda a, b, c, e: [(a, c), (b, c), (b, e), (a, e)]
    H.frame_ring("PosterCase", H.rrect(-w / 2, w / 2, 0.0, h, 0.035, 3), P_, -0.008, 0.062, 0.05, "c_br")
    H.frame_ring("PosterLip", H.rrect(-w / 2 + 0.05, w / 2 - 0.05, 0.05, h - 0.05, 0.012, 2), P_, -0.016, 0.05, 0.014, "c_bz")
    W2, H2 = w / 2 - 0.058, h - 0.116
    Q = lambda u, v, q: P_(u, 0.058 + v, q)          # the sheet: u -W2..W2, v 0..H2
    B = Batch("Poster")
    put = lambda poly, q, mk: B.plate(Q, poly, 0.0, 0.0065 * q + 0.01, mk, 0.0)
    T = lambda s, v, size, mk, u=0.0, q=3: H.text_mesh("PosterText", s, size, lambda a, b, c: Q(u + a, v + b, c), 0.0065 * q + 0.0165, mk, bold=0.004, res=1)
    put(R(-W2, W2, 0.0, H2), 0, {"pigeon": "c_am", "toast": "c_gr2", "love": "c_pk", "robot": "c_nv"}[art])
    if art == "pigeon":          # ATTACK OF THE ENORMOUS PIGEON
        for k, (u, v) in enumerate(((-0.36, 0.34), (-0.2, 0.22), (-0.06, 0.4), (0.1, 0.26), (0.24, 0.36))):
            put(R(u * w, (u + 0.13) * w, 0.2, 0.2 + v), 1 if k % 2 else 2, "c_bk" if k % 2 else "c_nv")
        put(c_ell(0.02, H2 * 0.5, 0.2, 0.27), 3, "c_dn")
        put([(-0.1, H2 * 0.44), (-0.36, H2 * 0.62), (-0.3, H2 * 0.4), (-0.1, H2 * 0.32)], 4, "c_nv")
        put(c_ell(0.07, H2 * 0.7, 0.12, 0.12), 4, "c_dn")
        put([(0.17, H2 * 0.73), (0.31, H2 * 0.68), (0.17, H2 * 0.655)], 3, "c_or")
        put(c_ell(0.1, H2 * 0.72, 0.042, 0.042, 12), 5, "c_iv")
        put(c_ell(0.108, H2 * 0.72, 0.018, 0.018, 12), 6, "c_bk")
        T("PIGEON!", H2 - 0.13, 0.15, "c_ox2")
        T("IT WANTS YOUR LUNCH", 0.1, 0.05, "c_bk")
    elif art == "toast":         # DAWN OF THE BREAD
        for k in range(7):
            a = _pi * (k + 0.28) / 7
            put([(0, H2 * 0.3)] + [(W2 * 0.96 * _c(a + e), H2 * 0.3 + W2 * 1.25 * _s(a + e)) for e in (0.0, 0.2)], 1, "c_am")
        put([(-0.22, H2 * 0.2), (0.22, H2 * 0.2)] + c_ell(0, H2 * 0.48, 0.27, 0.12, 12, 0.0, _pi), 2, "c_bz")
        put([(-0.18, H2 * 0.22), (0.18, H2 * 0.22)] + c_ell(0, H2 * 0.475, 0.22, 0.09, 12, 0.0, _pi), 3, "c_wt")
        for u in (-0.085, 0.085):
            put(c_ell(u, H2 * 0.44, 0.034, 0.045, 12), 4, "c_bk")
        put([(-0.09, H2 * 0.35), (-0.045, H2 * 0.32), (0.045, H2 * 0.32), (0.09, H2 * 0.35)], 4, "c_ox")
        put(R(-W2 + 0.008, W2 - 0.008, 0.008, H2 * 0.235), 5, "c_bk")
        T("DAWN OF", H2 - 0.11, 0.078, "c_iv", q=2)
        T("THE BREAD", H2 - 0.23, 0.092, "c_iv", q=2)
        T("IT ROSE.", 0.16, 0.09, "c_am", q=5)
    elif art == "love":          # LOVE IN THE TIME OF FALLOUT
        hc = H2 * 0.47
        for s in (-1, 1):
            B.plate(Q, c_ell(s * 0.125, hc + 0.1, 0.14, 0.14, 20), 0.0, 0.0165, "c_ox2", 0.0)
        put([(0, hc - 0.27), (0.248, hc + 0.03), (0.2, hc + 0.1), (-0.2, hc + 0.1), (-0.248, hc + 0.03)], 2, "c_ox2")
        for k in range(3):
            a = _pi / 2 + k * 2 * _pi / 3
            put([(0.045 * _c(a - 0.5), hc + 0.045 * _s(a - 0.5))] + [(0.15 * _c(a - 0.5 + e * 0.25), hc + 0.15 * _s(a - 0.5 + e * 0.25)) for e in range(5)] + [(0.045 * _c(a + 0.5), hc + 0.045 * _s(a + 0.5))], 3, "c_am")
        put(c_ell(0, hc, 0.028, 0.028, 12), 3, "c_am")
        T("LOVE IN THE", H2 - 0.1, 0.07, "c_nv")
        T("FALLOUT", H2 - 0.22, 0.13, "c_ox2")
        T("THEY GLOWED", 0.135, 0.056, "c_nv")
        T("FOR EACH OTHER", 0.06, 0.056, "c_nv")
    else:                        # THE LAST ROBOT
        put(c_ell(0.12, H2 * 0.62, 0.2, 0.2, 24), 1, "c_am")
        put(R(-0.17, 0.17, H2 * 0.36, H2 * 0.62), 2, "c_ch")
        put(R(-0.24, 0.24, 0.16, H2 * 0.33), 2, "c_st")
        put(R(-0.06, 0.06, H2 * 0.32, H2 * 0.37), 3, "c_sd")
        for u in (-0.08, 0.08):
            put(c_ell(u, H2 * 0.52, 0.046, 0.046, 14), 3, "c_rd")
        for k in range(5):
            put(R(-0.1 + k * 0.042, -0.07 + k * 0.042, H2 * 0.39, H2 * 0.435), 3, "c_bk")
        put(R(-0.012, 0.012, H2 * 0.615, H2 * 0.7), 2, "c_ch")
        put(c_ell(0, H2 * 0.71, 0.028, 0.028, 12), 3, "c_rd")
        T("ROBOT", H2 - 0.11, 0.125, "c_iv")
        T("HE JUST WANTED OIL", 0.085, 0.048, "c_am")
    B.done()
    G = Batch("PosterGlass")      # the pane: a few fangs left in the putty
    for q in range(3):
        u = r.choice((-1, 1))
        a, L = r.uniform(0.1, 0.2), r.uniform(0.12, 0.3)
        v = 0.0 if q < 2 else H2
        G.plate(Q, [(u * W2, v), (u * (W2 - a), v), (u * W2, v + (L if v == 0.0 else -L))], 0.05, 0.062 + 0.007 * q, "c_gl", 0.0)
    G.done()
    if lamp:     # a hooded strip lamp, long dead
        for s in (-1, 1):
            H.sweep_tube("PosterArm", H.smooth_path([P_(s * w * 0.28, h + 0.07, 0.0), P_(s * w * 0.28, h + 0.12, 0.08), P_(s * w * 0.28, h + 0.09, 0.15)], 4), 0.008, "c_br", 8)
        hood = [(0.0, 0.035), (0.03, 0.028), (0.045, 0.0), (0.042, -0.02), (0.036, -0.02), (0.038, 0.0), (0.026, 0.022), (0.0, 0.028), (-0.026, 0.022), (-0.038, 0.0), (-0.036, -0.02), (-0.042, -0.02), (-0.045, 0.0), (-0.03, 0.028)]
        H.loft_rings("PosterHood", [[P_(u, h + 0.06 + b, 0.15 + a) for (a, b) in hood] for u in (-w * 0.36, w * 0.36)], "c_br")
        H.tb("PosterTube", P_(-w * 0.34, h + 0.055, 0.15), P_(w * 0.34, h + 0.055, 0.15), 0.013, "bulb_dead", 10)


# ------------------------------------------------------------------------------------ the front
CASES = ((0.6, "love"), (5.05, "toast"), (9.5, "pigeon"))     # poster cases: 1.1 wide, y 0.9 to 2.5
PIERS = (2.14, 9.06)


def c_front():
    W = WF_F
    ed = 0.022
    cases = [(a - 0.01, a + 1.11, 0.89, 2.51) for (a, _k) in CASES]
    doors = [(DOOR_L[0] - 0.135, DOOR_L[1] + 0.135, 0.0, 2.54), (DOOR_R[0] - 0.135, DOOR_R[1] + 0.135, 0.0, 2.54)]
    # street level: oxblood glass tile, black courses at the foot and head, brass strips between
    ox = lambda a, y, r: "c_ox" if r.random() < 0.8 else "c_ox2"
    bk = lambda a, y, r: "c_bk"
    gone = lambda a, y: math.hypot((a - 10.5) / 0.55, (y - 0.75) / 0.42) < 1 or math.hypot((a - 2.45) / 0.36, (y - 2.2) / 0.5) < 1
    for (a, b) in ((-0.05, DOOR_L[0] - 0.32), (DOOR_L[1] + 0.32, DOOR_R[0] - 0.32), (DOOR_R[1] + 0.32, X1 + 0.05)):      # the doors' steps cover the rest
        H.rb("Plinth", a, b, 0.0, 0.16, -0.06, 0.02, 0.015, "c_cd")
    for (y0, y1, bw, bh, pick, sd) in ((0.165, 0.5, 0.62, 0.335, bk, 1), (0.53, 2.52, 0.62, 0.498, ox, 2), (2.55, 2.97, 0.62, 0.42, bk, 3)):
        c_blocks("GlassTile", W, -0.016, X1 + 0.016, y0, y1, cases + doors, bw, bh, 8010 + sd, pick, gone=0.03, broken=0.12, t=0.024, g=0.007, missing=gone, bevel=0.005)
        for (V, sg) in ((WF_W, 0), (WF_E, 1)):       # the tile turns the corner onto the brick
            c_blocks("GlassTile", V, 0.0, 0.5, y0, y1, [], 0.5, bh, 8020 + sd + sg * 5, pick, gone=0.08, broken=0.2, t=0.024, g=0.007, bevel=0.005)
    for y in (0.515, 2.535):
        for (a, b, _q, _r) in rect_minus(-0.03, X1 + 0.03, y, y + 0.01, [(d[0], d[1], 0, 3) for d in doors]):
            H.sweep_tube("TileStrip", [W.P(a, y, 0.012), W.P(b, y, 0.012)], 0.02, "c_br", 10)
    # a green glazed ledge closes the tile under the terracotta, either side of the marquee
    led = [(2.975, 0.0), (2.975, 0.05), (2.99, 0.075), (3.02, 0.085), (3.05, 0.085), (3.08, 0.075), (3.09, 0.05), (3.14, 0.045), (3.15, 0.0)]
    c_run("Ledge", W, led, -0.085, MARQ[0] - 0.08, 2, "c_gr", 81, 0.6)
    c_run("Ledge", W, led, MARQ[1] + 0.08, X1 + 0.085, 2, "c_gr", 85, 0.6)
    for (V, s) in ((WF_W, 0), (WF_E, 1)):
        c_run("Ledge", V, [(y, d - 0.007 if d else 0.0) for (y, d) in led], 0.008, 0.5, 1, "c_gr", 87 + s, 0.6)
    # over it, glazed terracotta: reeds at the ends, plain blocks behind the sign
    cream = lambda a, y, r: r.choice(("c_tc", "c_tc", "c_tc", "c_tc2", "c_tc3"))
    bare = lambda a, y: math.hypot((a - 8.2) / 0.5, (y - 5.95) / 0.45) < 1
    c_blocks("Terracotta", W, PIERS[0] + 0.12, PIERS[1] - 0.12, 5.52, 7.4, [], 0.68, 0.47, 8031, cream, gone=0.0, broken=0.13, t=0.03, missing=bare, glue="c_mo")
    c_blocks("Terracotta", W, -ed, X1 + ed, 3.16, 3.5, [(MARQ[0] - 0.07, MARQ[1] + 0.07, 0, 9)], 0.6, 0.34, 8032, cream, gone=0.0, broken=0.1, t=0.03)
    c_blocks("Terracotta", W, PIERS[0] + 0.1, MARQ[0] - 0.07, 3.5, 5.52, [], 0.5, 0.5, 8035, cream, gone=0.0, t=0.03)
    c_blocks("Terracotta", W, MARQ[1] + 0.07, PIERS[1] - 0.1, 3.5, 5.52, [], 0.5, 0.5, 8036, cream, gone=0.0, t=0.03)
    for (V, s) in ((WF_W, 0), (WF_E, 1)):
        c_blocks("Terracotta", V, 0.0, 0.5, 3.16, 7.94, [], 0.5, 0.478, 8033 + s, cream, gone=0.03, broken=0.16, t=0.03, glue="c_mo")
    r = rnd(8041)
    lost = {(1, 5, 2), (1, 4, 2), (0, 1, 0)}                      # broken away: the brick behind
    stump = {(1, 5, 1), (1, 4, 1), (1, 5, 3), (0, 1, 1)}          # what is left over or under it
    for (b0, side) in ((-ed, 0), (PIERS[1] + 0.17, 1)):
        b1 = (PIERS[0] - 0.17) if side == 0 else X1 + ed
        n = 7
        w = (b1 - b0) / n
        for i in range(n):
            x = b0 + w * (i + 0.5)
            cuts = [3.51, 4.5, 5.5, 6.5, 7.39]
            for k in range(4):
                if (side, i, k) in lost:
                    continue
                y0, y1 = cuts[k] + 0.004, cuts[k + 1] - 0.004
                st = (side, i, k) in stump
                foot = st and (k == 3 or side == 0)       # its lower end is the broken one
                if foot:
                    y0 += r.uniform(0.1, 0.25)
                elif st:
                    y1 -= r.uniform(0.1, 0.3)
                R_ = w / 2 - 0.004
                arc = [(R_ * _c(_pi * q / 10), 0.1 * _s(_pi * q / 10) + 0.012) for q in range(11)] + [(-R_, -0.008), (R_, -0.008)]
                jag = [0.09 * H.N3((q * 0.9, i, k + 0.4), 1.0) if st else 0.0 for q in range(13)]
                H.loft_rings("Reed", [[W.P(x + u, yy + (jag[q] if (yy == y0) == foot else 0.0), d) for q, (u, d) in enumerate(arc)] for yy in (y0, y1)], cream(0, 0, r))
    # the two patina columns: reeded shafts in drums, a stepped foot, a fan for a capital
    for x in PIERS:
        for k in range(6):
            y0, y1 = 3.55 + k * 0.6, 3.55 + (k + 1) * 0.6 - 0.005
            ring = []
            for q in range(31):
                t = _pi * q / 30
                rr = 0.155 + 0.014 * abs(_s(t * 5))
                ring.append((rr * _c(t), rr * _s(t) * 0.95 + 0.01))
            ring += [(-0.15, -0.008), (0.15, -0.008)]
            H.loft_rings("Column", [[W.P(x + u, yy, d) for (u, d) in ring] for yy in (y0, y1)], "c_gr" if (k + int(x)) % 3 else "c_gr3", sharp=30)
        for i, (y0, y1, q, mk) in enumerate(((3.17, 3.4, 0.2, "c_tc2"), (3.39, 3.522, 0.18, "c_br"), (3.512, 3.56, 0.172, "c_gr2"), (7.14, 7.2, 0.172, "c_gr2"), (7.2, 7.28, 0.18, "c_br"))):
            H.loft_rings("ColumnRing", [[W.P(x + u, yy, d) for (u, d) in [(q * _c(_pi * e / 14), q * 0.95 * _s(_pi * e / 14) + 0.01) for e in range(15)] + [(-q, -0.022 - 0.007 * i), (q, -0.022 - 0.007 * i)]] for yy in (y0, y1)], mk)
        B = Batch("ColumnFan")
        for e in range(7):
            t0, t1 = _pi * e / 7 + 0.03, _pi * (e + 1) / 7 - 0.03
            tm = (t0 + t1) / 2
            hh = 0.58 - 0.035 * abs(e - 3)
            B.plate(W.P, [(x + 0.07 * _c(t0), 7.3 + 0.07 * _s(t0)), (x + 0.3 * _c(t0), 7.3 + hh * _s(t0)), (x + 0.33 * _c(tm), 7.3 + (hh + 0.06) * _s(tm)), (x + 0.3 * _c(t1), 7.3 + hh * _s(t1)), (x + 0.07 * _c(t1), 7.3 + 0.07 * _s(t1))],
                    0.0, 0.1 - 0.012 * abs(e - 3), ("c_gr", "c_br", "c_gr3")[e % 3], 0.012)
        B.plate(W.P, [(x + 0.075 * _c(_pi * e / 10), 7.28 + 0.085 * _s(_pi * e / 10)) for e in range(11)], 0.0, 0.13, "c_br", 0.012)
        B.done()
    # the frieze: chevrons and rising suns in green, oxblood and brass on a cream band
    c_run("FriezeBead", W, [(7.4, 0.0), (7.4, 0.04), (7.42, 0.055), (7.45, 0.055), (7.47, 0.04), (7.47, 0.0)], -0.05, X1 + 0.05, 6, "c_gr", 91)
    B = Batch("Frieze")
    n = 26
    w = (X1 + 2 * ed) / n
    for i in range(n):
        a, b = -ed + i * w + 0.004, -ed + (i + 1) * w - 0.004
        pier = next((p for p in PIERS if a < p + 0.37 and b > p - 0.37), None)
        if pier is not None:
            B.plate(W.P, [(a, 7.48), (b, 7.48), (b, 7.985), (a, 7.985)], 0.0, 0.03, "c_tc", 0.006)
            continue
        B.plate(W.P, [(a, 7.48), (b, 7.48), (b, 7.985), (a, 7.985)], 0.0, 0.03, "c_tc" if i % 5 else "c_tc2", 0.006)
        m = (a + b) / 2
        if i % 2:
            for k, mk in enumerate(("c_gr", "c_ox2", "c_br")):
                y = 7.53 + k * 0.13
                for s in (-1, 1):
                    B.plate(W.P, [(m, y + 0.09), (m, y + 0.17), (m + s * 0.17, y + 0.08), (m + s * 0.17, y)], 0.02, 0.048, mk, 0.008)
        else:
            for k in range(5):
                t0, t1 = _pi * k / 5 + 0.05, _pi * (k + 1) / 5 - 0.05
                B.plate(W.P, [(m + 0.075 * _c(t0), 7.54 + 0.075 * _s(t0)), (m + 0.175 * _c(t0), 7.54 + 0.36 * _s(t0)), (m + 0.175 * _c(t1), 7.54 + 0.36 * _s(t1)), (m + 0.075 * _c(t1), 7.54 + 0.075 * _s(t1))], 0.02, 0.046 if k % 2 == 0 else 0.039, "c_br" if k % 2 == 0 else "c_gr", 0.008)
            B.plate(W.P, [(m + 0.06 * _c(_pi * k / 8), 7.53 + 0.07 * _s(_pi * k / 8)) for k in range(9)], 0.02, 0.056, "c_ox2", 0.008)
    B.done()
    back = TOP - T * PENT_TAN
    prof = [(7.99, 0.0), (7.99, 0.05), (8.02, 0.065), (8.1, 0.065), (8.12, 0.09), (8.2, 0.09), (8.22, 0.1), (8.27, 0.135), (8.34, 0.16), (8.36, 0.175), (8.43, 0.175), (8.45, 0.165), (8.47, 0.165),
            (8.49, 0.185), (8.545, 0.185), (TOP + 0.01, 0.0), (back + 0.012, -T - 0.012), (back - 0.07, -T - 0.012), (8.4, -0.04)]
    out = c_run("Cornice", W, prof, 0.01, X1 - 0.01, 9, "c_tc2")
    nose = [(y, d) for (y, d) in prof[1:15]] + [(TOP + 0.01, 0.0), (7.99, 0.0)]      # round both corners, mitered, and back along the sides
    for (x, s) in ((0.0, -1), (X1, 1)):
        out.append(H.loft_rings("Cornice", [[(x - s * k, y, -d) for (y, d) in nose] if k is not None else [(x + s * d, y, -d) for (y, d) in nose] for k in (0.014, None)] +
                                [[(x + s * (d if d else -0.008), y, 0.46) for (y, d) in nose]], "c_tc2", sharp=35.0))
    for o in out:
        H.densify(o, 0.34)
        H.paint_rules(o, [("c_gr", lambda p, n: min(p.y - 8.478, 0.02 - p.z), ["c_tc2"]),
                          ("c_dust", lambda p, n: H.N3((p.x, p.y * 0.35, p.z), 3.4, 4) + 0.3 * H.N3(p, 9, 2) - 0.36, ["c_tc2"])])


# ------------------------------------------------------------------------------------ the brick sides
def c_brick(W, L, skip, stars, piers, arches, coping_gone=()):
    """A plain brick side: piers on stone feet, a soldier course, corbels under a tile coping, blind
    arches with their plaster falling out, tie-rod stars. skip: spans (a0, a1, y0, y1) kept clear."""
    sd = {("x", 1): 1, ("z", -1): 2, ("z", 1): 3}[(W.axis, W.out)]
    r = rnd(8200 + sd)
    lo = 0.0 if W.axis == "x" else 0.505

    def stone(base, a, b, y0, y1, d, mk, rr=0.014):
        B = Batch(base)
        B.plate(W.P, [(a, y0), (b, y0), (b, y1), (a, y1)], 0.0, d, mk, rr)
        B.done()
    for (a, b, _u, _v) in rect_minus(lo, L, 0.0, 0.1, skip):
        H.loft_rings("Plinth", [[W.P(q, y, d) for (y, d) in ((0.0, 0.0), (0.0, 0.05), (0.2, 0.05), (0.26, 0.02), (0.26, 0.0))] for q in (a, b)], "c_cd")
    for a in piers:
        W.box("Pier", a, a + 0.42, 0.42, 7.5, 0.0, 0.075, "city_brick")
        for (y0, y1, e, d, mk) in ((0.008, 0.34, 0.05, 0.13, "c_cd"), (0.34, 0.42, 0.03, 0.11, "c_cd"), (3.93, 4.2, 0.02, 0.1, "c_cc"), (7.5, 7.6, 0.03, 0.11, "c_cc")):
            stone("PierStone", a - e, a + 0.42 + e, y0, y1, d, mk)
    B = Batch("Soldier")
    a = lo + 0.02
    while a < L - 0.08:
        if not any(k - 0.1 < a < k + 0.45 for k in piers) and r.random() > 0.03 and not any(s[0] < a < s[1] and s[3] > 3.95 for s in skip):
            B.plate(W.P, [(a, 3.96), (a + 0.078, 3.96), (a + 0.078, 4.17), (a, 4.17)], 0.0, r.uniform(0.016, 0.026), r.choice(("c_bk1", "c_bk2", "c_bk2")), 0.0)
        a += 0.092
    B.done()
    a = lo + 0.12
    while a < L - 0.2:      # corbels: two bricks, the upper one further out
        W.box("Corbel", a, a + 0.2, 7.72, 7.86, 0.0, 0.045, "city_brick")
        W.box("Corbel", a, a + 0.2, 7.86, 8.0, 0.0, 0.09, "city_brick")
        a += 0.42
    W.box("CorbelCourse", lo, L, 8.0, 8.14, 0.0, 0.1, "city_brick")
    rise = 0.3
    for (ac, hw, y0, y1, kind) in arches:
        B = Batch("ArchBrick")
        N = 15
        for q in range(N):
            t0, t1 = _pi * q / N + 0.012, _pi * (q + 1) / N - 0.012
            key = q == N // 2
            k = 0.26 if key else 0.19
            B.plate(W.P, [(ac + hw * _c(t0), y1 + rise * _s(t0)), (ac + (hw + k) * _c(t0), y1 + (rise + k) * _s(t0)), (ac + (hw + k) * _c(t1), y1 + (rise + k) * _s(t1)), (ac + hw * _c(t1), y1 + rise * _s(t1))],
                    0.0, 0.065 if key else 0.04, "c_tc2" if key else r.choice(("c_bk1", "c_bk2")), 0.006)
        B.done()
        stone("ArchSill", ac - hw - 0.14, ac + hw + 0.14, y0 - 0.1, y0, 0.1, "c_cc")

        def inside(a, y, ac=ac, hw=hw, y0=y0, y1=y1):
            if abs(a - ac) >= hw:
                return hw - abs(a - ac)
            return min(hw - abs(a - ac), y - y0, y1 - y + rise * math.sqrt(1 - ((a - ac) / hw) ** 2))
        if kind == "fan":
            c_fan(W, ac, (y0 + y1) / 2 + 0.16, hw - 0.04)
        else:
            rough = lambda a, y, s=ac: H.N3((a, y, s), 1.5, 3) + 0.35 * H.N3((a, y, s), 5, 1)
            c_film("ArchPlaster", W, lambda a, y: min(inside(a, y) - 0.004, 0.16 - rough(a, y)), ac - hw, ac + hw, y0, y1 + rise, 0.008, "c_cd", 0.12)
            c_film("ArchPlaster", W, lambda a, y: min(inside(a, y) - 0.02, 0.03 - rough(a, y)), ac - hw, ac + hw, y0, y1 + rise, 0.0155, "c_dust", 0.12)
    for (a, y) in stars:
        c_star(W, a, y)
    back = TOP - T * PENT_TAN
    up = 0.0 if W.axis == "x" else -0.007
    n = round((L - lo) / 0.62)
    e = 0.05 if W.axis == "x" else 0.0
    for i in range(n):      # salt-glazed coping tiles, each bell lapping the next
        if i in coping_gone:
            continue
        u, v = lo - (e if i == 0 else 0) + (L - lo) * i / n, lo + (L - lo) * (i + 1) / n + ((e or -0.01) if i == n - 1 else -0.006)
        rg = []
        for (q, k) in ((u, 0.016), (u + 0.1, 0.0), (v, 0.0)):
            ring = [(TOP - 0.15, 0.03), (TOP - 0.16, 0.085 + k), (TOP - 0.14, 0.1 + k)]
            ring += [(TOP - 0.062 + up + (0.055 + k * 0.4) * _s(t), 0.01 + (0.085 + k) * _c(t)) for t in [_pi / 2 * z / 4 for z in range(5)]]
            ring += [(back + up + k * 0.5 + 0.004, -T - 0.012), (back - 0.07, -T - 0.012), (TOP - 0.2, -0.02)]
            rg.append([W.P(q, y, d) for (y, d) in ring])
        H.loft_rings("CopingTile", rg, r.choice(("c_bz", "c_bz", "c_bk1")))


def c_fan(W, a, y, R):
    """The big exhaust fan: a belled ring, a dark throat, bent blades, a wire guard."""
    ax = "z" if W.axis == "x" else "x"
    o = W.P(a, y, 0.0)
    s = W.out
    H.hoop("FanRing", [(s * h, q) for (h, q) in ((0.0, R), (0.13, R), (0.15, R - 0.02), (0.14, R - 0.05), (0.05, R - 0.07), (0.0, R - 0.07))], o, ax, "c_gr2", 40)
    H.revolve("FanThroat", [(s * -0.008, R - 0.06), (s * 0.009, R - 0.06), (s * 0.009, 0.0)], o, ax, "c_bk", 36)
    H.revolve("FanHub", [(0.0, 0.09), (s * 0.08, 0.09), (s * 0.1, 0.06), (s * 0.1, 0.0)], o, ax, "c_sd", 20)
    for k in range(5):
        t = 2 * _pi * k / 5 + 0.3
        e, f = Vector((_c(t), _s(t))), Vector((-_s(t), _c(t)))
        rg = []
        for (q, hw, tw) in ((0.06, 0.05, 0.02), (R * 0.5, 0.13, 0.028), (R - 0.1, 0.17, 0.02)):
            pts = [(-hw, 0.045 - tw), (hw, 0.045 + tw), (hw, 0.051 + tw), (-hw, 0.051 - tw)]
            rg.append([W.P(a + e.x * q + f.x * u, y + e.y * q + f.y * u, d) for (u, d) in pts])
        H.loft_rings("FanBlade", rg, "c_st")
    for q in (0.3, 0.55, 0.8):
        H.hoop("FanGuard", [(s * (0.118 + 0.006 * _s(t)), R * q + 0.006 * _c(t)) for t in [2 * _pi * i / 6 for i in range(6)]], o, ax, "c_gm", 32)
    for k in range(4):
        t = _pi * k / 4 + 0.2
        H.tb("FanGuard", W.P(a + (R - 0.05) * _c(t), y + (R - 0.05) * _s(t), 0.118), W.P(a - (R - 0.05) * _c(t), y - (R - 0.05) * _s(t), 0.118), 0.006, "c_gm", 6)


def c_pipe(W, a, seed):
    """A cast iron downspout: a leader head with a molded lip, collars at the joints, a kicked shoe."""
    q = W.P
    H.loft_rings("LeaderHead", [[q(a + u, y, 0.14 + v) for (u, v) in H.rrect(-s * 1.35, s * 1.35, -s * 0.9, s * 0.9, 0.02, 3)] for (y, s) in ((7.3, 0.05), (7.42, 0.085), (7.6, 0.1), (7.62, 0.115), (7.66, 0.115), (7.67, 0.1))], "c_gr2")
    o = H.sweep_tube("Pipe", H.smooth_path([q(a, 7.32, 0.14), q(a, 5.0, 0.14), q(a, 2.5, 0.14), q(a, 0.4, 0.14), q(a, 0.2, 0.165), q(a, 0.1, 0.29)], 3), 0.05, "c_gr2", 12)
    H.rust_on(o, "c_gr2", seed, 0.45, k=2.4, L=0.26, **C_RUST)
    for y in (0.65, 2.45, 4.6, 6.6):
        H.hoop("PipeCollar", [(-0.05, 0.049), (-0.05, 0.064), (0.03, 0.064), (0.05, 0.072), (0.05, 0.049)], q(a, y, 0.14), "y", "c_gr2", 9)
        B = Batch("PipeStrap")
        B.plate(W.P, [(a - 0.1, y - 0.018), (a + 0.1, y - 0.018), (a + 0.1, y + 0.018), (a - 0.1, y + 0.018)], 0.0, 0.1, "c_gm", 0.0)
        B.done()


def c_ads():
    # west: a whole wall of painted promises
    W = WF_W
    a0, a1, y0, y1 = 3.75, 9.1, 4.42, 7.42
    c_film("AdField", W, c_worn(3, a0, a1, y0, y1, 0.34), a0, a1, y0, y1, 0.008, "c_gr2")
    c_film("AdBand", W, c_worn(5, a0 + 0.15, a1 - 0.15, 4.6, 5.14, 0.36, 0.03), a0 + 0.15, a1 - 0.15, 4.6, 5.14, 0.0155, "c_ox")
    m = (a0 + a1) / 2
    for (s, y, h, mk, t, q) in (("RIALTO", 6.6, 1.02, "c_tc", 0.0165, 0.56), ("TALKING PICTURES", 5.6, 0.42, "c_am", 0.0165, 0.46), ("COOL INSIDE  5 CENTS", 4.87, 0.29, "c_tc", 0.024, 0.6)):
        o = c_text("AdText", W, s, m, y, h, mk, 0.0, t, bold=0.012)
        if t < 0.02:
            H.rust_on(o, mk, int(h * 90), q, k=1.9, L=0.2, stain="c_gr2", rust="c_gr2")
    # back: what the yard is called, and where the door is
    W = WF_B
    c_film("AdField", W, c_worn(9, 3.72, 7.2, 4.6, 6.6, 0.3), 3.72, 7.2, 4.6, 6.6, 0.008, "c_nv")
    o = c_text("AdText", W, "THE RIALTO", 5.46, 6.02, 0.39, "c_tc", 0.0, 0.0165, bold=0.01)
    H.rust_on(o, "c_tc", 12, 0.62, k=1.9, L=0.2, stain="c_nv", rust="c_nv")
    c_text("AdText", W, "ENTRANCE IN FRONT", 5.46, 5.46, 0.22, "c_am", 0.0, 0.0165, bold=0.006)
    c_text("AdText", W, "YES, ALL THE WAY AROUND", 5.46, 5.06, 0.17, "c_tc", 0.0, 0.0165, bold=0.003)
    # east: a paste-up by the hole
    W = WF_E
    c_film("AdField", W, c_worn(15, 3.6, 5.9, 1.35, 2.75, 0.4, 0.05), 3.6, 5.9, 1.35, 2.75, 0.008, "c_tc2", 0.1)
    o = c_text("AdText", W, "NO REFUNDS", 4.75, 2.25, 0.225, "c_ox2", 0.0, 0.0165, bold=0.012)
    H.rust_on(o, "c_ox2", 3, 0.7, k=2.4, L=0.15, stain="c_tc2", rust="c_tc2")
    c_text("AdText", W, "(WE CHECKED)", 4.75, 1.8, 0.17, "c_bk", 0.0, 0.0165, bold=0.004)


def c_outside():
    c_front()
    for (a, art) in CASES:
        c_poster(WF_F, a + 0.55, 0.9, 1.1, 1.6, art, lamp=art != "toast", seed=int(a))
    c_brick(WF_W, Z1, _grow([EXIT_W], 0.32), [(3.95, 3.55), (6.4, 3.55), (8.9, 3.55), (10.0, 7.0), (12.7, 7.0)], (3.1, 9.3, 13.18), [(11.35, 0.72, 4.75, 6.0, "plaster")], (14,))
    c_brick(WF_E, Z1, [(5.95, 10.25, 0.0, 4.3)], [(3.8, 7.0), (6.35, 7.0), (9.0, 7.0), (12.0, 3.4), (12.9, 7.0)], (3.1, 10.7, 13.18), [(4.95, 0.72, 4.75, 6.0, "plaster"), (7.75, 0.72, 4.75, 6.0, "fan"), (9.8, 0.5, 4.75, 6.0, "plaster")], (7, 8))
    c_brick(WF_B, X1, [(1.6, 3.6, 0.0, 1.5)], [(0.9, 3.5), (4.3, 3.5), (6.5, 3.5), (8.6, 3.5), (5.46, 7.1)], (0.0, 3.2, 7.9, X1 - 0.42), [(1.9, 0.72, 4.75, 6.0, "plaster"), (9.5, 0.72, 4.75, 6.0, "plaster")], (4,))
    c_ads()
    c_pipe(WF_W, 8.2 + 0.75, 3)
    c_pipe(WF_E, 12.4, 5)
    c_pipe(WF_B, 7.45, 7)
    # the electric service on the back wall: a main switch, a meter, conduit up to a weatherhead
    H.rb("SwitchBox", 4.5, 4.95, 1.5, 2.15, Z1 - 0.01, Z1 + 0.16, 0.02, "c_st")
    H.rb("SwitchDoor", 4.53, 4.92, 1.54, 2.11, Z1 + 0.15, Z1 + 0.175, 0.008, "c_sd")
    H.tb("SwitchArm", (4.97, 1.8, Z1 + 0.08), (5.03, 1.98, Z1 + 0.08), 0.012, "c_rd", 8)
    H.tb("SwitchArm", (4.93, 1.8, Z1 + 0.08), (4.98, 1.8, Z1 + 0.08), 0.02, "c_gm", 10)
    H.rb("MeterBox", 5.25, 5.55, 1.6, 2.0, Z1 - 0.01, Z1 + 0.12, 0.015, "c_st")
    H.revolve("MeterGlass", [(0.0, 0.105), (0.02, 0.105), (0.06, 0.09), (0.085, 0.05), (0.09, 0.0)], (5.4, 1.84, Z1 + 0.115), "z", "c_ch", 26)
    H.tb("Conduit", (4.94, 1.65, Z1 + 0.06), (5.26, 1.65, Z1 + 0.06), 0.018, "c_st", 10)
    H.sweep_tube("Conduit", H.smooth_path([(5.4, 1.99, Z1 + 0.05), (5.4, 2.7, Z1 + 0.05), (5.4, 3.7, Z1 + 0.05), (5.4, 4.3, Z1 + 0.05), (5.4, 4.42, Z1 + 0.11), (5.4, 4.38, Z1 + 0.2)], 4), 0.024, "c_st", 12)
    H.sweep_tube("Conduit", [(4.72, 1.51, Z1 + 0.07), (4.72, 0.0, Z1 + 0.07)], 0.02, "c_st", 12)
    for y in (2.5, 3.4, 4.25):
        H.rb("ConduitClip", 5.35, 5.45, y - 0.012, y + 0.012, Z1 - 0.01, Z1 + 0.08, 0.004, "c_gm")


# ------------------------------------------------------------------------------------ the marquee
def c_marquee():
    x0, x1, z0, z1 = MARQ
    yb, yt = MARQ_Y
    F = WF("x", z0, -1)
    # the tin roof: standing-seam pans on the slope
    sl = math.radians(52)
    L = (z1 - z0) / _c(sl)
    S_ = lambda u, v, w: (u, yt + v * _s(sl) + w * _c(sl), z0 + v * _c(sl) - w * _s(sl))
    n = 14
    w = (x1 - x0) / n
    B = Batch("RoofPan")
    for i in range(n):
        a, b = x0 + i * w + 0.003, x0 + (i + 1) * w - 0.003
        B.plate(S_, [(a, -0.03), (b, -0.03), (b, L * 0.52), (a, L * 0.52)], 0.0, 0.012, "c_gr2", 0.003)
        B.plate(S_, [(a, L * 0.52 - 0.04), (b, L * 0.52 - 0.04), (b, L - 0.01), (a, L - 0.01)], 0.012, 0.0195, "c_gr2", 0.003)
    H.rust_on(B.done(), "c_gr2", 41, 0.5, k=1.5, L=0.26, stain="c_gr", rust="hstain")
    for i in range(n + 1):
        H.sweep_tube("RoofSeam", [S_(x0 + i * w, -0.03, 0.018), S_(x0 + i * w, L - 0.02, 0.026)], 0.016, "c_gr2", 8)
    H.loft_rings("RoofFlash", [[(x, yy, zz) for (yy, zz) in ((5.36, -0.15), (5.42, -0.1), (5.6, -0.045), (5.6, 0.02), (5.36, 0.02))] for x in (x0 - 0.032, x1 + 0.032)], "c_st")
    # the cheeks: oxblood enamel with three cream speed lines and a big R
    for (V, s) in ((WF("z", x0, -1), 0), (WF("z", x1, 1), 1)):
        o = H.plate("Cheek", [(z0 + 0.01, yb + 0.005), (-0.04, yb + 0.005), (-0.04, yt + 1.36 * math.tan(sl) - 0.03), (z0 + 0.01, yt - 0.02)], [], V.P, 0.0, 0.016, "c_ox2")
        H.rust_on(o, "c_ox2", 50 + s, 0.4, k=2.2, L=0.1, **C_RUST)
        for k in range(3):
            y = yb + 0.24 + 0.11 * k
            H.sweep_tube("CheekLine", [V.P(z0 + 0.05, y, 0.016), V.P(-0.12, y, 0.016)], 0.02, "c_tc", 10)
        c_text("CheekLetter", V, "R", -0.5, 4.12, 0.75, "c_am", 0.0, 0.026, bold=0.03)
        rk = [(-0.02, 0.0), (-0.02, 0.05), (0.0, 0.065), (0.05, 0.065), (0.07, 0.05), (0.07, 0.0)]      # a bullnose up the slope's edge
        nn = Vector((0, _c(sl), -_s(sl)))
        sg = -1 if s == 0 else 1
        xe = x0 if s == 0 else x1
        H.loft_rings("CheekRake", [[tuple(Vector(S_(xe, v, 0.0)) + nn * (a - 0.035) + Vector((sg * (b - 0.01), 0, 0))) for (a, b) in rk] for v in (0.02, L - 0.03)], "c_br")
        for k in range(6):
            p = Vector(S_(xe, 0.28 + k * 0.34, 0.0)) + nn * -0.01
            c_bulb("RakeBulb", (xe + sg * 0.052, p.y, p.z), "-x" if sg < 0 else "x", 0.03, (k * 5 + s) % 4 != 1)
    # rails: a wide bullnose at the board's foot with the running lights in it, a stepped one on top
    quart = [_pi / 2 * k / 6 for k in range(1, 6)]
    path = [(x0, z1 - 0.02), (x0, z0 + 0.12)] + [(x0 + 0.12 - 0.12 * _c(t), z0 + 0.12 - 0.12 * _s(t)) for t in quart] + [(x0 + 0.12, z0), (x1 - 0.12, z0)]
    path += [(x1 - 0.12 + 0.12 * _s(t), z0 + 0.12 - 0.12 * _c(t)) for t in quart] + [(x1, z0 + 0.12), (x1, z1 - 0.02)]
    sec = [(-0.1, 2.985), (0.03, 2.985), (0.055, 3.0), (0.065, 3.025), (0.065, 3.105), (0.055, 3.125), (0.03, 3.135), (-0.06, 3.135), (-0.06, 3.02), (-0.1, 3.02)]
    o = H.wrap_bar("MarqueeRail", path, sec, "c_br")
    H.rust_on(o, "c_br", 61, 0.44, k=2.4, L=0.12, stain="c_bz", rust="hstain")
    for (lo, hi, d, mk) in ((yt - 0.09, yt - 0.045, 0.045, "c_br"), (yt - 0.05, yt + 0.01, 0.07, "c_ox2"), (yt + 0.005, yt + 0.04, 0.05, "c_br")):
        H.rb("MarqueeCrown", x0 - 0.02 - d, x1 + 0.02 + d, lo, hi, z0 - d, z0 + 0.03, 0.012, mk)
    n = 25
    for i in range(n):
        if i != 17:          # one socket lost altogether
            c_bulb("RailBulb", (x0 + 0.2 + (x1 - x0 - 0.4) * i / (n - 1), 3.066, z0 - 0.064), "-z", 0.03, (i * 7) % 5 not in (1, 2) or i == 12)
    # the letter board: five milk glass lights; one smashed over its dead tubes, two still lit
    n = 5
    w = (x1 - x0 - 0.06) / n
    y0, y1 = 3.14, 3.612
    B = Batch("MilkGlass")
    bk = Batch("BoardBack")
    bk.plate(F.P, [(x0 + 0.032, y0 + 0.008), (x1 - 0.032, y0 + 0.008), (x1 - 0.032, y1 + 0.02), (x0 + 0.032, y1 + 0.02)], 0.0, 0.006, "c_gm", 0.0)
    bk.done()
    for i in range(n):
        a, b = x0 + 0.03 + w * i + 0.012, x0 + 0.03 + w * (i + 1) - 0.012
        H.rb("BoardMullion", a - 0.022, a - 0.002, y0 - 0.01, y1 + 0.01, z0 - 0.028, z0, 0.004, "c_st")
        if i == 4:
            hole = [(a + 0.72, y0 + 0.1), (a + 0.84, y0 + 0.05), (a + 0.98, y0 + 0.12), (a + 1.14, y0 + 0.08), (a + 1.19, y0 + 0.24), (a + 1.1, y0 + 0.4), (a + 0.95, y0 + 0.34), (a + 0.82, y0 + 0.43), (a + 0.68, y0 + 0.3)]
            H.plate("MilkGlass", [(a, y0), (b, y0), (b, y1), (a, y1)], [hole], F.P, 0.026, 0.032, "c_milk")
        else:
            B.plate(F.P, [(a, y0), (b, y0), (b, y1), (a, y1)], 0.0, 0.032, "c_glow" if i in (0, 3) else "c_milk", 0.0)
    H.rb("BoardMullion", x1 - 0.042, x1 - 0.022, y0 - 0.01, y1 + 0.01, z0 - 0.028, z0, 0.004, "c_st")
    B.done()
    a = x0 + 0.03 + w * 4
    for yy in (y0 + 0.14, y0 + 0.32):
        H.tb("BoardTube", (a + 0.02, yy, z0 - 0.0155), (a + w - 0.02, yy, z0 - 0.0155), 0.009, "bulb_dead", 10)
    for yy in (y0 + 0.02, y0 + 0.232, y0 + 0.25, y1 - 0.012):
        H.rb("LetterRail", x0 + 0.02, x1 - 0.02, yy - 0.004, yy + 0.004, z0 - 0.044, z0 - 0.02, 0.003, "c_sd")
    r = rnd(8111)
    pit = 0.262
    for (txt, yy, mk) in (("DAWN OF THE BREAD 2", y0 + 0.356, "c_bk"), ("HELD OVER   40TH YEAR", y0 + 0.126, "c_ox2")):
        for k, ch in enumerate(txt):
            if ch == " " or (txt[0] == "D" and k == 3) or (txt[0] == "H" and k == 6):
                continue
            x = (x0 + x1) / 2 + pit * (len(txt) - 1) / 2 - pit * k
            tl, dy = math.radians(r.choice((0, 0, 0, 0, 2, -2))), 0.0
            if txt[0] == "H" and k == 15:
                tl, dy = math.radians(-24), -0.02
            G = lambda u, v, q, x=x, yy=yy, tl=tl, dy=dy: F.P(x - (u * _c(tl) - v * _s(tl)), yy + dy + u * _s(tl) + v * _c(tl), 0.034 + q)
            H.text_mesh("BoardLetter", ch, 0.185, G, 0.016, mk, bold=0.012, res=1)
    # the soffit: pressed tin coffers, a lamp in every one
    B = Batch("SoffitTin")
    nx, nz = 13, 2
    cx, cz = (x1 - x0 - 0.24) / nx, (z1 - z0 - 0.14) / nz
    D = lambda u, v, q: (u, yb - q, v)
    lamps = []
    for i in range(nx):
        for j in range(nz):
            a, b = x0 + 0.12 + cx * i, z0 + 0.12 + cz * j
            if (i, j) == (9, 1):      # a coffer fallen out: the joists
                continue
            for (e, q1, mk, bv) in ((0.004, 0.014, "c_tc2", 0.004), (0.05, 0.026, "c_tc", 0.008), (0.1, 0.038, "c_tc2", 0.008)):
                B.plate(D, [(a + e, b + e), (a + cx - e, b + e), (a + cx - e, b + cz - e), (a + e, b + cz - e)], 0.0, q1, mk, bv)
            live = (i * 3 + j * 5) % 7 not in (0, 3)
            lamps.append((c_bulb("MarqueeBulb", (a + cx / 2, yb - 0.037, b + cz / 2), "-y", 0.045, live), live))
    B.done()
    a, b = x0 + 0.12 + cx * 9, z0 + 0.12 + cz
    for k in range(3):
        H.rb("SoffitJoist", a + 0.04 + k * 0.17, a + 0.09 + k * 0.17, yb - 0.012, yb + 0.01, b + 0.01, b + cz - 0.01, 0.004, "c_wd")
    print("MARQUEELAMPS " + " ".join("(%.3f %.3f %.3f)%s" % (*p, "*" if q else "") for (p, q) in lamps))
    # tie rods with turnbuckles up to star plates
    for x in (3.68, 7.52):
        p, q = Vector((x, yt + 0.07, z0 + 0.06)), Vector((x, 6.05, -0.05))
        H.tb("TieRod", tuple(p + (p - q).normalized() * 0.1), tuple(q), 0.014, "c_gm", 10)
        d = (q - p).normalized()
        m = p + (q - p) * 0.45
        H.tb("Turnbuckle", tuple(m - d * 0.12), tuple(m + d * 0.12), 0.028, "c_sd", 12)
        H.hoop("TieEye", [(0.012 * _c(t), 0.035 + 0.012 * _s(t)) for t in [2 * _pi * k / 8 for k in range(8)]], (x, yt + 0.06, z0 + 0.05), "x", "c_gm", 18)
        c_star(WF("x", -0.028, -1), x, 6.05, 0.16)


# ------------------------------------------------------------------------------------ the box office
def c_boxoffice():
    X, Z, R = KX, KZ, KR
    O = (X, 0.0, Z)
    with clutter("BoxOffice", col=("hull", ("BoxOfficeBase", "BoxOfficeCap")), separate=True):
        H.revolve("BoxOfficePlinth", [(0.008, 0.0), (0.008, 0.62), (0.05, 0.62), (0.07, 0.605), (0.075, 0.5), (0.075, 0.0)], O, "y", "c_cd", 48)
        H.revolve("BoxOfficeBase", [(0.07, 0.0), (0.07, 0.55), (1.0, 0.55), (1.0, 0.0)], O, "y", "c_bk", 16)
        n = 20       # curved glass tile round the drum
        B = Batch("BoxOfficeTile")
        r = rnd(8120)
        for j, (y0, y1) in enumerate(((0.085, 0.27), (0.33, 0.55), (0.555, 0.775), (0.835, 0.985))):
            for i in range(n):
                t0, t1 = 2 * _pi * (i + (0.5 if j == 2 else 0)) / n + 0.006, 2 * _pi * (i + 1 + (0.5 if j == 2 else 0)) / n - 0.006
                if r.random() < 0.05:
                    continue
                mk = "c_bk" if j in (0, 3) else ("c_ox" if (i + j) % 4 else "c_ox2")
                for h in range(2):
                    a, b = t0 + (t1 - t0) * h / 2, t0 + (t1 - t0) * (h + 1) / 2
                    at_ = lambda q, t, y: (X + q * _c(t), y, Z + q * _s(t))
                    B.face([at_(0.562, a, y0), at_(0.562, b, y0), at_(0.562, b, y1), at_(0.562, a, y1)], mk, (_c((a + b) / 2), 0, _s((a + b) / 2)))
                    for (y, up) in ((y1, 1), (y0, -1)):
                        B.face([at_(0.545, a, y), at_(0.545, b, y), at_(0.562, b, y), at_(0.562, a, y)], mk, (0, up, 0))
        o = B.done()
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
        bm.to_mesh(o.data)
        bm.free()
        for y in (0.3, 0.805):
            H.hoop("BoxOfficeBand", [(-0.028, 0.545), (-0.022, 0.572), (0.0, 0.582), (0.022, 0.572), (0.028, 0.545)], (X, y, Z), "y", "c_br", 48)
        H.revolve("BoxOfficeSill", [(0.99, 0.5), (0.99, 0.6), (1.0, 0.618), (1.03, 0.625), (1.05, 0.618), (1.06, 0.6), (1.06, 0.0)], O, "y", "c_ch", 48)
        H.hoop("BoxOfficeHead", [(2.08, 0.49), (2.08, 0.54), (2.1, 0.56), (2.165, 0.56), (2.165, 0.49)], O, "y", "c_br", 40)
        H.revolve("BoxOfficeCap", [(2.16, 0.0), (2.16, 0.62), (2.44, 0.62), (2.44, 0.0)], O, "y", "c_ox2", 16)
        H.revolve("BoxOfficeCapSkin", [(2.154, 0.0), (2.154, 0.622), (2.446, 0.622), (2.446, 0.0)], O, "y", "c_ox2", 48)      # the hull's 16 sides stay under it
        for y in (2.185, 2.415):
            H.hoop("BoxOfficeCapBand", [(-0.02, 0.61), (-0.016, 0.632), (0.0, 0.638), (0.016, 0.632), (0.02, 0.61)], (X, y, Z), "y", "c_br", 48)
        H.revolve("BoxOfficeRoof", [(2.435, 0.6), (2.45, 0.6), (2.46, 0.585), (2.49, 0.47), (2.495, 0.4), (2.515, 0.4), (2.54, 0.3), (2.555, 0.2), (2.585, 0.18), (2.6, 0.08), (2.62, 0.035), (2.65, 0.03), (2.66, 0.045), (2.69, 0.058), (2.73, 0.045), (2.755, 0.0)], O, "y", "c_gr", 40, sharp=30)
        Rt = lambda u, v, w: (X - (0.619 + w) * _s(u / 0.62), v, Z - (0.619 + w) * _c(u / 0.62))
        H.text_on("BoxOfficeText", "TICKETS", 0.125, lambda u, v, w: Rt(u, 2.3 + v, w), 0.012, "c_am", bold=0.006, L=0.07)
        po, pi_ = _kring(R, 0.0), _kring(R - 0.01, 0.0)
        for i in range(8):
            (a0, _, b0), (a1, _, b1) = po[i], po[(i + 1) % 8]
            (u0, _, w0), (u1, _, w1) = pi_[i], pi_[(i + 1) % 8]
            H.tb("BoxOfficePost", (a0, 1.055, b0), (a0, 2.1, b0), 0.022, "c_br", 14)
            H.revolve("BoxOfficeFoot", [(1.055, 0.04), (1.085, 0.038), (1.1, 0.026), (1.1, 0.0)], (a0, 0.0, b0), "y", "c_br", 14)
            if i in (3, 4):      # the cashier's door: an oxblood panel
                hull("BoxOfficeDoor", [(x, y, z) for (x, z) in ((a0, b0), (a1, b1), (u0 * 0.98 + X * 0.02, w0 * 0.98 + Z * 0.02), (u1 * 0.98 + X * 0.02, w1 * 0.98 + Z * 0.02)) for y in (1.066, 2.086)], "c_ox", collide=False)
                continue
            if i == 6:           # smashed
                for (p, q, hh) in ((0.0, 0.3, 0.36), (0.24, 0.6, 0.16), (0.7, 1.0, 0.24)):
                    hull("BoxOfficeShard", [(s0[0] + (s1[0] - s0[0]) * f, y, s0[1] + (s1[1] - s0[1]) * f) for (s0, s1) in (((a0, b0), (a1, b1)), ((u0, w0), (u1, w1))) for (f, y) in ((p, 1.044), (q, 1.044), (p if p < 0.5 else q, 1.06 + hh))],
                         "city_glass_dirty", collide=False)
                continue
            hull("BoxOfficeGlass", [(x, y, z) for (x, z) in ((a0, b0), (a1, b1), (u0, w0), (u1, w1)) for y in (1.066, 2.092)], "city_glass_dirty", collide=False)
            H.tb("BoxOfficeRail", (a0, 1.86, b0), (a1, 1.86, b1), 0.017, "c_br", 8)
        fz = Z - R * _c(math.radians(22.5))
        H.hoop("BoxOfficeGrille", [(-0.02, 0.062), (-0.02, 0.086), (0.016, 0.09), (0.016, 0.06)], (X, 1.6, fz), "z", "c_br", 26)
        for k in range(5):
            u = -0.044 + k * 0.022
            hh = math.sqrt(0.066 ** 2 - u * u)
            H.tb("BoxOfficeGrille", (X + u, 1.6 - hh, fz - 0.008), (X + u, 1.6 + hh, fz - 0.008), 0.004, "c_br", 6)
        H.loft_rings("BoxOfficeTray", [[(X + u, y, fz - 0.03 + v) for (u, v) in H.rrect(-a, a, -b, b, 0.02, 3)] for (y, a, b) in ((1.05, 0.16, 0.085), (1.075, 0.16, 0.085), (1.075, 0.145, 0.07), (1.066, 0.135, 0.06))], "c_br")
        # inside: the till, a ticket roll, the last card, a stool, a dead lamp
        H.rb("BoxOfficeTill", X - 0.31, X - 0.01, 1.055, 1.15, Z - 0.08, Z + 0.18, 0.015, "c_wd")
        H.loft_rings("BoxOfficeTillTop", [[(xx, 1.145 + v, Z + 0.05 + u) for (u, v) in ((-0.11, 0.0), (0.11, 0.0), (0.11, 0.17), (0.05, 0.19), (0.0, 0.17), (-0.04, 0.08), (-0.11, 0.04))] for xx in (X - 0.29, X - 0.03)], "c_br")
        for i in range(4):
            for j in range(2):
                H.tb("BoxOfficeTillKey", (X - 0.25 + i * 0.06, 1.19 + j * 0.035, Z - 0.02 + j * 0.02), (X - 0.25 + i * 0.06, 1.215 + j * 0.035, Z - 0.035 + j * 0.02), 0.012, "c_iv", 10)
        H.revolve("BoxOfficeRoll", [(0.0, 0.0), (0.0, 0.07), (0.035, 0.07), (0.035, 0.022), (0.02, 0.02), (0.02, 0.0)], (X + 0.12, 1.056, Z - 0.05), "y", "c_rd", 26)
        with H.sub((X + 0.2, 1.06, Z - 0.28), pitch=14):
            H.rb("BoxOfficeCard", -0.1, 0.1, 0.0, 0.15, -0.003, 0.003, 0.001, "c_pa")
            H.text_mesh("BoxOfficeCardText", "BACK IN 5", 0.032, lambda u, v, w: (-u, 0.075 + v, -0.0025 - w), 0.007, "c_ox2", bold=0.003, res=0)
        H.tb("BoxOfficeStool", (X + 0.05, 1.055, Z + 0.24), (X + 0.05, 1.32, Z + 0.24), 0.018, "c_ch", 10)
        H.rb("BoxOfficeSeatBack", X - 0.11, X + 0.21, 1.28, 1.62, Z + 0.2, Z + 0.27, 0.03, "c_ox2")
        H.tb("BoxOfficeLampStem", (X, 2.17, Z), (X, 2.0, Z), 0.008, "c_gm", 8)
        H.revolve("BoxOfficeLamp", [(0.0, 0.0), (0.0, 0.016), (-0.03, 0.02), (-0.06, 0.036), (-0.085, 0.03), (-0.1, 0.0)], (X, 2.005, Z), "y", "bulb_dead", 16)


# ------------------------------------------------------------------------------------ inside: shared
def c_dado(W, spans, h, pw=0.72):
    """Walnut paneling along face W up to h: base, rails and stiles, raised panels, a cap."""
    rail, pan = Batch("DadoRail"), Batch("DadoPanel")
    for (a0, a1) in spans:
        if a1 - a0 < 0.12:
            continue
        c_run("DadoBase", W, [(0.016, 0.0), (0.016, 0.045), (0.13, 0.045), (0.16, 0.034), (0.17, 0.02), (0.17, 0.0)], a0 - 0.008, a1 + 0.008, 1, "city_wood_dark")
        c_run("DadoCap", W, [(h - 0.05, 0.0), (h - 0.05, 0.03), (h - 0.025, 0.05), (h + 0.005, 0.055), (h + 0.02, 0.045), (h + 0.02, 0.0)], a0 - 0.008, a1 + 0.008, 1, "city_wood_dark")
        rail.plate(W.P, [(a0, 0.16), (a1, 0.16), (a1, 0.27), (a0, 0.27)], 0.0, 0.024, "city_walnut", 0.005)
        rail.plate(W.P, [(a0, h - 0.15), (a1, h - 0.15), (a1, h - 0.04), (a0, h - 0.04)], 0.0, 0.024, "city_walnut", 0.005)
        n = max(1, round((a1 - a0) / pw))
        w = (a1 - a0) / n
        for i in range(n + 1):
            u, v = max(a0, a0 + w * i - 0.05), min(a1, a0 + w * i + 0.05)
            rail.plate(W.P, [(u, 0.27), (v, 0.27), (v, h - 0.15), (u, h - 0.15)], 0.0, 0.024, "city_walnut", 0.005)
        for i in range(n):
            u, v = a0 + w * i + 0.085, a0 + w * (i + 1) - 0.085
            if v - u > 0.08:
                pan.plate(W.P, [(u, 0.305), (v, 0.305), (v, h - 0.185), (u, h - 0.185)], 0.0, 0.026, "city_oak", 0.022)
    rail.done()
    pan.done()


def c_drape(base, W, a0, a1, yt, yb, mk, seed, d=0.07, amp=0.035, pitch=0.16, rows=5, torn=None, scoop=0.0, gather=0.0):
    """Pleated velvet on face W between a0 and a1. torn(a, y) > 0: that part is gone. scoop pulls
    the hem up at the middle (a swag); gather draws the cloth in at mid height."""
    n = max(8, round((a1 - a0) / pitch) * 4)
    m = (a0 + a1) / 2
    bm = bmesh.new()
    V = []
    for j in range(rows + 1):
        v = j / rows
        row = []
        for i in range(n + 1):
            t = i / n
            hem = yb + scoop * (2 * t - 1) ** 2 + 0.03 * H.N3((t * 7, seed, 0), 1.0)
            a = a0 + (a1 - a0) * t
            a = m + (a - m) * (1 - gather * _s(_pi * v) ** 2)
            ph = 2 * _pi * (a1 - a0) / pitch * t + 0.7 * H.N3((t * 5, seed, v), 1.0)
            row.append(bm.verts.new(g2b(W.P(a, yt + (hem - yt) * v, d + amp * (0.55 + 0.45 * v) * _s(ph) + 0.012 * H.N3((t * 9, v * 4, seed), 1.0)))))
        V.append(row)
    k = Vector(W.P(0, 0, 1)) - Vector(W.P(0, 0, 0))
    k = Vector((k.x, -k.z, k.y))
    for j in range(rows):
        for i in range(n):
            q = [V[j][i], V[j + 1][i], V[j + 1][i + 1], V[j][i + 1]]
            f = bm.faces.new(q)
            f.normal_update()
            if f.normal.dot(k) < 0:
                f.normal_flip()
    if torn:
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        g = lambda p, *_n: torn(p.x if W.axis == "x" else p.z, p.y)
        H.isocut(bm, g, lambda *a: True)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if g(b2g(f.calc_center_median())) > 0], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    return H.obj_from(base, bm, [mk], 75)


def c_exit(W, a, y):
    """An exit sign: a pressed steel box, a green glass face, EXIT in white."""
    P_ = c_on(W, a, y)
    R = lambda s: [(-0.3 + s, -0.11 + s), (0.3 - s, -0.11 + s), (0.3 - s, 0.11 - s), (-0.3 + s, 0.11 - s)]
    B = Batch("ExitSign")
    B.plate(P_, R(-0.012), 0.0, 0.07, "c_gm", 0.008)
    B.plate(P_, R(0.022), 0.06, 0.078, "c_bk", 0.003)
    B.done()
    H.text_mesh("ExitText", "EXIT", 0.12, P_, 0.089, "exit", bold=0.012, res=1)


def c_sconce(W, a, y, live):
    """A fan sconce: a stepped brass plate, an uplight bowl, the lamp standing in it."""
    P_ = c_on(W, a, y)
    B = Batch("SconcePlate")
    for (e, q, mk) in ((1.0, 0.022, "c_br"), (0.72, 0.036, "c_bz")):
        B.plate(P_, [(-0.05 * e, -0.2 * e), (0.05 * e, -0.2 * e), (0.12 * e, 0.12 * e), (0.07 * e, 0.22 * e), (0, 0.27 * e), (-0.07 * e, 0.22 * e), (-0.12 * e, 0.12 * e)], 0.0, q, mk, 0.006)
    B.done()
    H.sweep_tube("SconceArm", H.smooth_path([P_(0, -0.1, 0.02), P_(0, -0.13, 0.08), P_(0, -0.07, 0.12)], 3), 0.012, "c_br", 8)
    c = P_(0, 0.0, 0.12)
    H.revolve("SconceBowl", [(-0.08, 0.0), (-0.075, 0.03), (-0.04, 0.065), (0.0, 0.088), (0.012, 0.092), (0.01, 0.084), (-0.035, 0.055), (-0.04, 0.0)], c, "y", "c_br", 16)
    H.revolve("SconceBulb", [(-0.045, 0.0), (-0.04, 0.022), (0.0, 0.03), (0.04, 0.05), (0.08, 0.048), (0.11, 0.026), (0.12, 0.0)], c, "y", "lit" if live else "bulb_dead", 12)
    return P_(0, 0.05, 0.12)


def c_fans(base, W_or_none, pts, R, mks, place):
    """Deco fans as flat print: pts [(u, v)], R their size; place(u, v) -> Godot point."""
    B = Batch(base)
    o = Vector(place(0, 0))
    n = (Vector(place(1, 0)) - o).cross(Vector(place(0, 1)) - o)
    if W_or_none is not None:
        n = Vector(W_or_none.P(0, 0, 1)) - Vector(W_or_none.P(0, 0, 0))
    else:
        n = Vector((0, 1, 0))
    for k, (u, v) in enumerate(pts):
        for e in range(3):
            t0, t1 = _pi * e / 3 + 0.08, _pi * (e + 1) / 3 - 0.08
            B.face([place(u + q * _c(t), v + q * _s(t)) for (q, t) in ((R * 0.3, t0), (R * (1 - 0.1 * abs(e - 1)), t0), (R * (1 - 0.1 * abs(e - 1)), t1), (R * 0.3, t1))], mks[e % len(mks)], n)
        B.face([place(u + R * 0.2 * _c(t), v + R * 0.2 * _s(t)) for t in (0.0, _pi / 3, 2 * _pi / 3, _pi)], mks[0], n)
    return B.done()


# ------------------------------------------------------------------------------------ the lobby
def c_lobby():
    WLf, WLb, WLw, WLe = WF("x", T, 1), WF("x", LZ, -1), WF("z", T, 1), WF("z", X1 - T, -1)
    x0, x1 = T, X1 - T
    g = 0.14
    spans = {"f": [(x0, DOOR_L[0] - g), (DOOR_L[1] + g, DOOR_R[0] - g), (DOOR_R[1] + g, x1)], "b": [(x0, AUD_L[0] - g), (AUD_L[1] + g, AUD_R[0] - g), (AUD_R[1] + g, x1)], "w": [(T, LZ)], "e": [(T, LZ)]}
    gaps = {"f": [(DOOR_L[0] - 0.2, DOOR_L[1] + 0.2, 0, 2.6), (DOOR_R[0] - 0.2, DOOR_R[1] + 0.2, 0, 2.6), (0.95, 2.3, 1.0, 2.95)],
            "b": [(AUD_L[0] - 0.2, AUD_L[1] + 0.2, 0, 2.6), (AUD_R[0] - 0.2, AUD_R[1] + 0.2, 0, 2.6), (2.75, 3.95, 1.0, 2.6), (7.25, 8.45, 1.0, 2.6), (4.05, 7.15, 1.9, 3.4)],
            "w": [(1.3, 3.1, 0.8, 2.65)], "e": [(1.3, 3.1, 0.8, 2.65)]}
    crown = [(3.4, 0.0), (3.4, 0.03), (3.44, 0.045), (3.46, 0.045), (3.5, 0.06), (3.58, 0.13), (3.62, 0.15), (3.66, 0.15), (3.69, 0.17), (3.699, 0.17), (3.699, 0.0)]
    for (k, W) in (("f", WLf), ("b", WLb), ("w", WLw), ("e", WLe)):
        c_dado(W, spans[k], 0.965)
        a0, a1 = (x0, x1) if W.axis == "x" else (T, LZ)
        c_run("Crown", W, crown, a0 - 0.008, a1 + 0.008, 2 if W.axis == "x" else 1, "c_tc")
        c_run("CrownBead", W, [(3.3, 0.0), (3.3, 0.02), (3.315, 0.028), (3.33, 0.02), (3.33, 0.0)], a0 - 0.008, a1 + 0.008, 1, "c_br")
        # wallpaper: gold and green fans in half drop, gone where damp has had the paper off
        damp = lambda a, y, k=k: H.N3((a, y, ord(k)), 0.75, 5) + 0.3 * H.N3((a, y, 3), 3.0, 2) - 0.33
        pts = []
        j = 0
        y = 1.12
        while y < 3.2:
            a = a0 + 0.18 + (0.2 if j % 2 else 0.0)
            while a < a1 - 0.15:
                if damp(a, y + 0.08) < -0.04 and not any(q[0] - 0.15 < a < q[1] + 0.15 and q[2] - 0.17 < y < q[3] for q in gaps[k]):
                    pts.append((a, y))
                a += 0.4
            y += 0.2
            j += 1
        c_fans("PaperFan", W, pts, 0.145, ("c_gr2", "c_br"), lambda u, v, W=W: W.P(u, v, 0.008))
        c_film("BarePlaster", W, lambda a, y, k=k: min(damp(a, y), y - 1.02, 3.28 - y, *[max(q[0] - a, a - q[1], q[2] - y, y - q[3]) for q in gaps[k]]), a0 + 0.01, a1 - 0.01, 1.0, 3.3, 0.0155, "c_dust", 0.2)
    # the letter board over the popcorn: prices, such as they are
    H.rb("MenuBack", 4.2, 7.0, 2.28, 3.16, LZ - 0.035, LZ + 0.005, 0.008, "c_bk")
    P_ = c_on(WLb, 5.6, 2.28)
    H.frame_ring("MenuFrame", H.rrect(-1.42, 1.42, -0.02, 0.9, 0.05, 3), P_, -0.02, 0.065, 0.05, "c_br")
    for i in range(5):
        yy = LZ - 0.035
        H.rb("MenuRail", 4.26, 6.94, 2.385 + 0.145 * i, 2.393 + 0.145 * i, yy - 0.006, yy + 0.002, 0.002, "c_gm")
    for (s, v, mk) in (("POPCORN", 0.71, "c_iv"), ("SODA", 0.565, "c_iv"), ("WATER", 0.42, "c_iv"), ("HOT DOG (ASK FIRST)", 0.275, "c_iv"), ("REFILLS FREE SINCE THE BOMBS", 0.145, "c_am")):
        size = 0.095 if v > 0.2 else 0.065
        o = H.text_mesh("MenuText", s, size, lambda u, b, w, v=v: P_(u - 0.35 if v > 0.2 else u, v + b, 0.03 + w), 0.021, mk, bold=0.003, res=0)
    for (s, v) in (("5c", 0.71), ("5c", 0.565), ("90", 0.42), ("2", 0.275)):
        H.text_mesh("MenuText", s, 0.095, lambda u, b, w, v=v: P_(u + 1.1, v + b, 0.03 + w), 0.021, "c_am", bold=0.003, res=0)
    c_poster(WLb, 3.35, 1.06, 1.0, 1.42, "robot", seed=4)
    c_poster(WLb, 7.85, 1.06, 1.0, 1.42, "toast", seed=5)
    c_poster(WLf, 1.62, 1.06, 1.0, 1.42, "pigeon", seed=6)
    c_text("SoonText", WLf, "COMING SOON", 1.62, 2.68, 0.14, "c_ox", 0.0, 0.02, bold=0.006)
    # ceiling: a plaster sunburst with the chandelier in its eye, flat bands round the room
    B = Batch("Medallion")
    D = lambda u, v, q: (5.6 + u, 3.7 - q, 2.2 + v)
    for k in range(16):
        t0, t1 = 2 * _pi * k / 16 + 0.03, 2 * _pi * (k + 1) / 16 - 0.03
        q = 1.0 if k % 2 else 0.8
        B.plate(D, [(0.3 * _c(t0), 0.3 * _s(t0)), (q * _c(t0), q * _s(t0)), ((q + 0.07) * _c((t0 + t1) / 2), (q + 0.07) * _s((t0 + t1) / 2)), (q * _c(t1), q * _s(t1)), (0.3 * _c(t1), 0.3 * _s(t1))], 0.0, 0.03, "c_tc" if k % 2 else "c_br", 0.0)
    B.done()
    H.revolve("MedallionEye", [(0.01, 0.32), (-0.03, 0.32), (-0.05, 0.3), (-0.05, 0.2), (-0.07, 0.16), (-0.08, 0.0)], (5.6, 3.7, 2.2), "y", "c_tc", 28)
    # carpet: dark red fans at the doors' ends of the room, runners with gold edges from the street
    pts = [(0.75 + 0.62 * i + (0.31 if j % 2 else 0), 0.62 + 0.5 * j) for j in range(7) for i in range(17)]
    pts = [(u, v) for (u, v) in pts if u < 10.5 and not (4.0 < u < 7.2 and 2.9 < v) and not (2.75 < u < 4.65 and v < 3.1) and not (6.55 < u < 8.45 and v < 3.1) and H.N3((u, 0, v), 0.9, 8) < 0.3]
    c_fans("CarpetFan", None, pts, 0.21, ("c_am", "c_ox2"), lambda u, v: (u, 0.023, v))
    for (q0, q1) in ((DOOR_L[0] + 0.1, DOOR_L[1] - 0.1), (DOOR_R[0] + 0.1, DOOR_R[1] - 0.1)):
        c_runner(q0, q1, T + 0.05, 3.0, 5 if q0 < 5 else 6)
    # rope posts: one knocked over, its rope with it
    for (x, z, fallen) in ((2.7, 2.6, False), (4.75, 2.6, True), (8.6, 2.4, False)):
        with H.sub((x, 0.016 if not fallen else 0.165, z), yaw=-18 if fallen else 0, roll=-88 if fallen else 0):
            H.revolve("RopePost", [(0.0, 0.0), (0.0, 0.15), (0.02, 0.15), (0.035, 0.12), (0.05, 0.045), (0.07, 0.026), (0.78, 0.024), (0.79, 0.04), (0.83, 0.04), (0.84, 0.026), (0.88, 0.026), (0.9, 0.048), (0.94, 0.055), (0.98, 0.036), (0.99, 0.0)], (0, 0, 0), "y", "c_br", 12)
    H.sweep_tube("Rope", H.smooth_path([(2.74, 0.8, 2.6), (2.95, 0.52, 2.63), (3.2, 0.2, 2.68), (3.45, 0.05, 2.75), (3.8, 0.04, 2.66), (4.1, 0.04, 2.78)], 4), 0.02, "c_ox", 8)
    H.hoop("RopeHook", [(0.009 * _c(t), 0.024 + 0.009 * _s(t)) for t in [_pi * k / 3 for k in range(6)]], (4.13, 0.04, 2.79), "y", "c_br", 12)


def c_runner(x0, x1, z0, z1, seed):
    """A strip of worn red carpet lying on the floor, a gold line down each side, a ragged end."""
    n = 8
    e = [z1 + 0.05 * H.N3((i * 0.8, seed, 0), 1.0) for i in range(n + 1)]
    B = Batch("Runner")
    B.plate(lambda u, v, w: (u, 0.016 + w, v), [(x0, z0), (x1, z0)] + [(x1 - (x1 - x0) * i / n, e[i]) for i in range(n + 1)], 0.0, 0.008, "c_ox", 0.0)
    for x in (x0 + 0.06, x1 - 0.1):
        B.face([(x, 0.031, z0 + 0.02), (x + 0.04, 0.031, z0 + 0.02), (x + 0.04, 0.031, z1 - 0.08), (x, 0.031, z1 - 0.08)], "c_am", (0, 1, 0))
    B.done()
    # foot traffic has worn the middle down to its backing
    bm = bmesh.new()
    m = (x0 + x1) / 2
    k = 10
    L = [(m - 0.16 - 0.13 * H.N3((i * 0.7, seed, 1), 1.0), z0 + 0.15 + (z1 - z0 - 0.4) * i / k) for i in range(k + 1)]
    Q = [(m + 0.16 + 0.13 * H.N3((i * 0.7, seed, 2), 1.0), p[1]) for i, p in enumerate(L)]
    V = [(bm.verts.new(g2b((a[0], 0.031, a[1]))), bm.verts.new(g2b((b[0], 0.031, b[1])))) for a, b in zip(L, Q)]
    for i in range(k):
        f = bm.faces.new([V[i][0], V[i + 1][0], V[i + 1][1], V[i][1]])
        f.normal_update()
        if f.normal.z < 0:
            f.normal_flip()
    H.obj_from("RunnerWear", bm, ["c_ox2"], 40)


def c_chandelier(x, z, y):
    """Two brass hoops of lamps under a stem, a frosted bowl in the middle (the light is in it)."""
    H.sweep_tube("ChandelierStem", [(x, y - 0.06, z), (x, y - 0.75, z)], 0.016, "c_br", 8)
    H.revolve("ChandelierCup", [(-0.08, 0.0), (-0.085, 0.07), (-0.11, 0.06), (-0.14, 0.02), (-0.14, 0.0)], (x, y, z), "y", "c_br", 16)
    for (yy, R_) in ((y - 0.42, 0.26), (y - 0.6, 0.46)):
        H.hoop("ChandelierRing", [(-0.035, R_ - 0.012), (-0.03, R_ + 0.012), (0.0, R_ + 0.018), (0.03, R_ + 0.012), (0.035, R_ - 0.012)], (x, yy, z), "y", "c_br", 28)
        n = 5 if R_ < 0.3 else 9
        for k in range(n):
            t = 2 * _pi * k / n + R_
            p = (x + (R_ + 0.0) * _c(t), yy + 0.035, z + R_ * _s(t))
            if not (R_ > 0.3 and k == 6):
                H.revolve("ChandelierLamp", [(0.0, 0.02), (0.02, 0.022), (0.03, 0.02), (0.06, 0.04), (0.09, 0.038), (0.12, 0.02), (0.13, 0.0)], p, "y", "bulb_dead" if k in (1, 5) else "lit", 8)
        for k in range(3):
            t = 2 * _pi * k / 3 + 0.4
            H.tb("ChandelierArm", (x, yy + 0.16, z), (x + R_ * _c(t), yy, z + R_ * _s(t)), 0.008, "c_br", 6)
    H.revolve("ChandelierBowl", [(0.06, 0.0), (0.06, 0.2), (0.03, 0.2), (-0.03, 0.17), (-0.08, 0.1), (-0.1, 0.03), (-0.1, 0.0)], (x, y - 0.72, z), "y", "lit", 20)
    H.hoop("ChandelierBowlRim", [(-0.02, 0.19), (-0.02, 0.212), (0.02, 0.212), (0.02, 0.19)], (x, y - 0.669, z), "y", "c_br", 20)
    H.revolve("ChandelierDrop", [(0.0, 0.03), (-0.02, 0.03), (-0.05, 0.012), (-0.08, 0.0)], (x, y - 0.81, z), "y", "c_br", 12)
    fixture_light("bulb", (x, y - 0.94, z), "on", rng=7.0, shadow=True)      # just under the bowl, which would shade it


def c_dome(x, y, z, state="on", rng=5.5):
    """A ceiling light: a stepped brass rose, a ribbed glass bowl with its lamp."""
    H.revolve("DomeRose", [(0.005, 0.2), (-0.015, 0.2), (-0.03, 0.18), (-0.035, 0.15), (-0.05, 0.145), (-0.05, 0.0)], (x, y, z), "y", "c_br", 14)
    H.revolve("DomeGlass", [(-0.045, 0.135), (-0.07, 0.14), (-0.11, 0.12), (-0.15, 0.07), (-0.165, 0.02), (-0.165, 0.0)], (x, y, z), "y", "bulb_dead" if state == "dead" else "lit", 14)
    H.revolve("DomeFinial", [(-0.16, 0.02), (-0.18, 0.018), (-0.2, 0.0)], (x, y, z), "y", "c_br", 8)
    if state != "dead":
        fixture_light("bulb", (x, y - 0.11, z), state, rng=rng)


# ------------------------------------------------------------------------------------ the auditorium
def c_pilaster(W, a):
    """A fluted pilaster from the dado to the frieze, gold at its foot and head."""
    B = Batch("Pilaster", sharp=30)
    place = W.P
    B.plate(place, [(a - 0.162, 0.016), (a + 0.162, 0.016), (a + 0.162, 1.1), (a - 0.162, 1.1)], 0.0, 0.12, "city_wood_dark", 0.012)
    B.plate(place, [(a - 0.15, 1.1), (a + 0.15, 1.1), (a + 0.15, 3.66), (a - 0.15, 3.66)], 0.0, 0.075, "c_tc2", 0.006)
    for k in range(4):
        u = a - 0.105 + 0.07 * k
        B.plate(place, [(u - 0.026, 1.2), (u + 0.026, 1.2), (u + 0.026, 3.56), (u - 0.026, 3.56)], 0.07, 0.1, "c_tc", 0.014)
    for (y0, y1, e, d) in ((1.08, 1.14, 0.175, 0.132), (1.14, 1.18, 0.16, 0.112), (3.6, 3.65, 0.16, 0.112)):
        B.plate(place, [(a - e, y0), (a + e, y0), (a + e, y1), (a - e, y1)], 0.0, d, "c_br", 0.01)
    for e in range(5):      # the capital: a gold fan
        t0, t1 = _pi * e / 5 + 0.04, _pi * (e + 1) / 5 - 0.04
        B.plate(place, [(a + 0.05 * _c(t0), 3.65 + 0.05 * _s(t0)), (a + 0.2 * _c(t0), 3.65 + 0.3 * _s(t0)), (a + 0.2 * _c(t1), 3.65 + 0.3 * _s(t1)), (a + 0.05 * _c(t1), 3.65 + 0.05 * _s(t1))], 0.0, 0.12 - 0.014 * abs(e - 2), "c_br" if e % 2 == 0 else "c_gr2", 0.01)
    B.done()


def c_skyline(W, a0, a1, seed, skip=()):
    """The painted town along the night sky: flat silhouettes in two depths, a few lit windows."""
    r = rnd(seed)
    n = Vector(W.P(0, 0, 1)) - Vector(W.P(0, 0, 0))
    B = Batch("Skyline")
    for (d, mk, h0, h1) in ((0.008, "c_plum", 1.0, 2.3), (0.016, "c_nv", 0.35, 1.5)):
        a = a0
        while a < a1 - 0.02:
            w = min(a1 - a, r.uniform(0.45, 1.1))
            h = r.uniform(h0, h1)
            u, v, y0, y1 = a, a + w, 4.3, 4.3 + h
            q = r.random()
            top = [(v, y1), (u, y1)]
            if q < 0.25:
                top = [(v, y1), ((u + v) / 2, y1 + 0.3), (u, y1)]
            elif q < 0.5:
                top = [(v, y1), (v - w * 0.25, y1), (v - w * 0.25, y1 + 0.25), (u + w * 0.25, y1 + 0.25), (u + w * 0.25, y1), (u, y1)]
            if len(top) == 6:
                B.face([W.P(p, y, d) for (p, y) in ((u, y0), (v, y0), (v, y1), (u, y1))], mk, n)
                B.face([W.P(p, y, d) for (p, y) in ((u + w * 0.25, y1), (v - w * 0.25, y1), (v - w * 0.25, y1 + 0.25), (u + w * 0.25, y1 + 0.25))], mk, n)
            else:
                B.face([W.P(p, y, d) for (p, y) in [(u, y0), (v, y0)] + top], mk, n)
            if mk == "c_nv":
                for i in range(int(w / 0.2)):
                    for j in range(int(h / 0.26)):
                        if r.random() < 0.3:
                            x, y = u + 0.07 + 0.2 * i, y0 + 0.09 + 0.26 * j
                            B.face([W.P(p, z, d + 0.007) for (p, z) in ((x, y), (x + 0.08, y), (x + 0.08, y + 0.12), (x, y + 0.12))], "c_am", n)
            a += w
    B.done()


def c_chunk(c, h, mk, seed, yaw=0.0, pitch=0.0, roll=0.0):
    """A broken slab: a box (c its middle, h its half size) that keeps its eight corners (they carry
    the collision hull) while its edges are gnawed in between."""
    M = _rot(yaw, pitch, roll)
    c = Vector(c)
    rings = []
    for (y, k) in ((-1.0, 0.0), (-0.35, 0.5), (0.45, 0.9), (1.0, 0.0)):
        ring = []
        for (a, b) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
            for i in range(7):
                t = i / 7
                x, z = (a[0] + (b[0] - a[0]) * t) * h[0], (a[1] + (b[1] - a[1]) * t) * h[2]
                bite = 0.0 if i == 0 else 0.035 + 0.1 * abs(H.N3((x * 4, y, z * 4 + seed), 1.0))
                f = 1 - (bite + (0.02 * k if i else 0.0)) / max(0.2, math.hypot(x, z))
                ring.append(tuple(c + M @ Vector((x * f, y * h[1], z * f))))
        rings.append(ring)
    return H.loft_rings("RoofChunk", rings, mk, sharp=28)


def c_auditorium():
    WAw, WAe, WAf, WAb = WF("z", T, 1), WF("z", X1 - T, -1), WF("x", AZ, 1), WF("x", Z1 - T, -1)
    g = 0.14
    c_dado(WAw, [(AZ, EXIT_W[0] - g), (EXIT_W[1] + g, Z1 - T)], 1.0, 0.85)
    c_dado(WAe, [(AZ, 6.05), (10.15, Z1 - T)], 1.0, 0.85)
    c_dado(WAf, [(T, AUD_L[0] - g), (AUD_L[1] + g, AUD_R[0] - g), (AUD_R[1] + g, X1 - T)], 1.0, 0.85)
    for a in (4.78, 6.95, 9.4, 11.45):
        c_pilaster(WAw, a)
    for a in (4.78, 10.45, 11.75):
        c_pilaster(WAe, a)
    for a in (2.8, 4.55, 6.65, 8.4):
        c_pilaster(WAf, a)
    rot = lambda s, lv: (lambda a, y: H.N3((a, y, s), 1.3, s) + 0.4 * H.N3((a, y, 1), 4.0, 1) - lv)
    for (W, a0, a1, sd, torn) in ((WAw, 4.95, 6.75, 1, None), (WAw, 7.15, 9.2, 2, lambda a, y: min(a - 8.1 + 0.3 * H.N3((a, y, 2), 3.0), 2.7 - y + 0.5 * (a - 8.1))),
                                  (WAe, 4.95, 5.85, 3, rot(6, 0.2)), (WAe, 10.65, 11.55, 4, None), (WAf, 3.0, 4.35, 5, rot(3, 0.25)), (WAf, 6.85, 8.2, 6, None)):
        c_drape("WallDrape", W, a0, a1, 3.6, 1.08, "c_ox" if sd % 2 else "c_ox2", sd, torn=torn)
        H.sweep_tube("DrapeRod", [W.P(a0 - 0.04, 3.61, 0.07), W.P(a1 + 0.04, 3.61, 0.07)], 0.02, "c_br", 8)
    # the gold frieze all round, then the painted town and the night over it
    fr = [(3.93, 0.0), (3.93, 0.05), (3.96, 0.07), (4.0, 0.07), (4.02, 0.05), (4.2, 0.05), (4.22, 0.08), (4.26, 0.12), (4.31, 0.12), (4.33, 0.1), (4.33, 0.0)]
    for (W, a0, a1, n) in ((WAw, AZ, Z1 - T, 3), (WAe, AZ, Z1 - T, 3), (WAf, T, X1 - T, 3)):
        c_run("Frieze2", W, fr, a0 - 0.008, a1 + 0.008, n, "c_br")
        B = Batch("FriezeKey")
        a = a0 + 0.2
        k = 0
        while a < a1 - 0.2:
            B.plate(W.P, [(a - 0.07, 4.11), (a, 4.04), (a + 0.07, 4.11), (a, 4.18)], 0.04, 0.066, ("c_ox2", "c_gr2")[k % 2], 0.0)
            a += 0.3
            k += 1
        B.done()
    c_skyline(WAw, AZ + 0.01, Z1 - T - 0.01, 8301)
    c_skyline(WAe, AZ + 0.01, Z1 - T - 0.01, 8302)
    # stars: on the ceiling and high on the walls, and a moon over the west side
    B = Batch("Star")
    r = rnd(8303)

    def star(place, n, q):
        B.face([place(q * (1 if k % 2 == 0 else 0.35) * _c(_pi * k / 4 + 0.3), q * (1 if k % 2 == 0 else 0.35) * _s(_pi * k / 4 + 0.3)) for k in range(8)], "c_iv", n)
    for _ in range(85):
        x, z = r.uniform(0.6, 10.6), r.uniform(4.8, 12.0)
        if not (CAVE[0] - 0.5 < x < CAVE[1] + 0.5 and CAVE[2] - 0.5 < z < CAVE[3] + 0.5):
            star(lambda u, v: (x + u, ROOF - 0.307, z + v), (0, -1, 0), r.uniform(0.03, 0.09))
    for W in (WAw, WAe):
        for _ in range(16):
            a, y = r.uniform(4.9, 12.8), r.uniform(6.85, 7.55)
            star(lambda u, v: W.P(a + u, y + v, 0.008), Vector(W.P(0, 0, 1)) - Vector(W.P(0, 0, 0)), r.uniform(0.03, 0.07))
    B.done()
    B = Batch("Moon")
    B.plate(WAw.P, c_ell(10.7, 7.0, 0.42, 0.42, 28), 0.0, 0.03, "c_tc", 0.01)
    for (a, y, q) in ((10.6, 7.1, 0.09), (10.85, 6.9, 0.06), (10.6, 6.82, 0.05)):
        B.plate(WAw.P, c_ell(a, y, q, q, 12), 0.02, 0.037, "c_tc2", 0.004)
    B.done()
    c_text("QuietText", WAf, "QUIET PLEASE", 5.6, 3.05, 0.2, "c_br", 0.0, 0.02, bold=0.01)
    c_text("QuietText", WAf, "THE PIGEONS ARE WATCHING", 5.6, 2.72, 0.078, "c_tc", 0.0, 0.012, bold=0.002)
    for (W, a, live) in ((WAw, 6.95, 1), (WAw, 9.4, 2), (WAe, 4.78, 0), (WAe, 11.75, 1)):
        p = c_sconce(WF("z", W.P(0, 0, 0.1)[0], W.out), a, 2.6, live)
        if live:
            fixture_light("bulb", p, "flicker" if live == 2 else "on", rng=5.0)
    c_exit(WAw, 10.4, 2.56)
    c_exit(WAf, 1.7, 2.66)
    # aisles
    c_runner(0.75, 2.55, AZ + 0.3, 11.5, 11)
    c_runner(8.65, 10.45, AZ + 0.3, 6.3, 12)
    # the projection port's brass bezel
    for W in (WAf, WF("x", LZ, -1)):
        H.frame_ring("PortFrame", H.rrect(-0.3, 0.3, -0.25, 0.25, 0.04, 3), c_on(W, 5.6, 5.2), -0.008, 0.04, 0.06, "c_br")
        B = Batch("PortGlass")
        B.plate(c_on(W, 5.6, 5.2), [(-0.25, -0.2), (0.25, -0.2), (0.25, 0.2), (-0.25, 0.2)], 0.0, 0.01, "c_bk", 0.0)
        B.done()


def c_screen(SZ):
    F = WF("x", SZ + 0.06, -1)          # depth 0.06 is the screen's face
    tear = lambda y, s: 0.16 * H.N3((y * 1.7, s, 0), 1.0) + 0.07 * H.N3((y * 6.0, s, 1), 1.0)
    ys = [1.0 + 4.6 * k / 22 for k in range(23)]
    with clutter("Screen", col=("box", ("ScreenHalf",)), separate=True):
        H.plate("ScreenHalf", [(1.3, 1.0)] + [(4.62 + tear(y, 1) - 0.22 * (5.6 - y) / 4.6, y) for y in ys] + [(1.3, 5.6)], [], F.P, 0.0, 0.06, "c_iv")
        H.plate("ScreenHalf", [(9.9, 5.6)] + [(6.85 + tear(y, 5) + 0.3 * (5.6 - y) / 4.6, y) for y in ys[::-1]] + [(9.9, 1.0)], [], F.P, 0.0, 0.06, "c_iv")
    for (s, x) in (("THE", 8.5), ("END?", 3.02)):
        o = H.text_mesh("ScreenText", s, 0.98, lambda u, v, w, x=x: F.P(x - u, 3.35 + v, 0.06 + w), 0.009, "c_gm", bold=0.02, res=2)
        H.rust_on(o, "c_gm", 7, 0.64, k=1.6, L=0.2, stain="c_iv", rust="c_iv")
    stain = lambda a, y: 0.75 - 0.9 * H.N3((a, 0, 4), 1.2, 4) - (5.55 - y) * 0.75 - 0.2 * H.N3((a, y, 4), 5.0, 2)
    for (a0, a1) in ((1.35, 4.2), (7.35, 9.85)):      # damp running down from the top edge
        c_film("ScreenStain", F, lambda a, y: min(stain(a, y), a - a0, a1 - a), a0, a1, 4.2, 5.58, 0.068, "c_tc2", 0.16)
    # its timber frame, the canvas laced to it
    for (x0, x1, y0, y1) in ((1.13, 10.07, 5.66, 5.8), (1.13, 4.72, 0.82, 0.94), (6.88, 10.07, 0.82, 0.94)):
        H.rb("ScreenFrame", x0, x1, y0, y1, SZ - 0.05, SZ + 0.1, 0.012, "c_wd")
    for x in (1.08, 9.98):
        H.rb("ScreenPost", x, x + 0.14, 0.015, 5.82, SZ - 0.055, SZ + 0.1, 0.012, "c_wd")
        H.tb("ScreenStay", (x + 0.07, 5.7, SZ + 0.1), (x + 0.07, 5.7, Z1 - T), 0.03, "c_gm", 8)
    for x in (4.6, 6.9):
        H.rb("ScreenPost", x, x + 0.1, 0.015, 0.96, SZ - 0.03, SZ + 0.08, 0.01, "c_wd")
    for (a0, a1, y0, y1, n) in ((1.4, 4.5, 5.56, 5.7, 20), (7.0, 9.8, 5.56, 5.7, 18)):
        pts = [(a0 + (a1 - a0) * k / n, y0 if k % 2 else y1, SZ - 0.06 if k % 2 == 0 else SZ - 0.008) for k in range(n + 1)]
        H.sweep_tube("ScreenLace", pts, 0.008, "c_tc2", 5)
    r = rnd(8501)
    for k in range(6):      # strips still hanging in the gap
        x, L, w = 4.85 + 0.35 * k + r.uniform(-0.06, 0.06), r.uniform(0.5, 2.1), r.uniform(0.06, 0.13)
        rg = []
        for j in range(9):
            v = j / 8
            c = (x + 0.12 * _s(v * 4 + k) * v, 5.67 - L * v, SZ + 0.02 + 0.1 * _s(v * 5 + k * 2) * v)
            t = 0.9 * _s(v * 3 + k) * v
            hw = w * (1 - 0.7 * v ** 2)
            rg.append([(c[0] + a * _c(t) - b * _s(t), c[1], c[2] + a * _s(t) + b * _c(t)) for (a, b) in ((-hw, -0.003), (hw, -0.003), (hw, 0.003), (-hw, 0.003))])
        H.loft_rings("ScreenStrip", rg, "c_iv", sharp=60)
    # the piece that came down lies in folds before the front row
    W0 = types_floor(11.75)
    c_drape("ScreenFallen", W0, 5.0, 6.8, 0.38, -0.35, "c_iv", 9, d=0.05, amp=0.03, pitch=0.35, rows=6)
    # curtains bunched at the sides, a swagged pelmet with a gold fringe over them
    Fc = WF("x", SZ, -1)
    Bc = WF("x", SZ - 0.16, 1)
    for (x0, x1, sd) in ((0.36, 1.35, 21), (9.85, 10.84, 22)):
        c_drape("Curtain", Fc, x0, x1, 6.3, 0.03, "c_ox2", sd, d=0.22, amp=0.085, pitch=0.2, rows=8, gather=0.3)
        c_drape("CurtainBack", Bc, x0, x1, 6.3, 0.03, "c_ox", sd, d=0.0, amp=0.02, pitch=0.2, rows=3, gather=0.3)
        m = (x0 + x1) / 2
        H.sweep_tube("CurtainTie", [Fc.P(m + 0.38 * _c(_pi * k / 8), 3.12 + 0.05 * _s(_pi * k / 4), 0.16 + 0.19 * _s(_pi * k / 8)) for k in range(9)], 0.035, "c_br", 8)
    H.rb("PelmetBoard", 0.34, 10.86, 5.95, 6.62, SZ - 0.1, SZ - 0.06, 0.008, "c_wd")
    H.loft_rings("PelmetCrown", [[Fc.P(a, y, d) for (y, d) in ((6.56, 0.075), (6.56, 0.36), (6.6, 0.4), (6.68, 0.42), (6.72, 0.46), (6.78, 0.46), (6.78, 0.075))] for a in (0.31, 10.89)], "c_br")
    n = 6
    w = (10.84 - 0.36) / n
    for k in range(n):
        a0, a1 = 0.36 + w * k, 0.36 + w * (k + 1)
        if k == 4:      # this swag has let go at one end
            c_drape("Swag", Fc, a0, a0 + w * 0.55, 6.58, 5.3, "c_ox", 35, d=0.3, amp=0.045, pitch=0.17, rows=5, scoop=0.25)
            continue
        c_drape("Swag", Fc, a0 + 0.01, a1 - 0.01, 6.58, 5.92, "c_ox", 30 + k, d=0.3, amp=0.04, pitch=0.22, rows=4, scoop=0.36)
        B = Batch("SwagFringe")
        for i in range(22):
            t0, t1 = i / 22, (i + 0.8) / 22
            y = lambda t: 5.92 + 0.36 * (2 * t - 1) ** 2
            B.face([Fc.P(a0 + w * t, yy, 0.348) for (t, yy) in ((t0, y(t0) + 0.03), (t1, y(t1) + 0.03), (t1, y(t1) - 0.075), (t0, y(t0) - 0.075))], "c_am", (0, 0, -1))
        B.done()
    for k in range(n + 1):      # tails and tassels where the swags meet
        a = 0.36 + w * k
        a = min(max(a, 0.46), 10.74)
        H.revolve("Tassel", [(0.0, 0.0), (0.0, 0.045), (-0.04, 0.05), (-0.07, 0.03), (-0.08, 0.045), (-0.24, 0.06), (-0.24, 0.0)], Fc.P(a, 6.45, 0.37), "y", "c_br", 10)
    # two horn cabinets behind the screen
    zb = Z1 - T
    for x in (4.1, 7.3):
        H.rb("Speaker", x - 0.42, x + 0.42, 0.016, 1.5, zb - 0.5, zb - 0.01, 0.02, "c_wd")
        H.hoop("SpeakerRing", [(0.01, 0.31), (-0.03, 0.31), (-0.04, 0.29), (-0.03, 0.26), (0.01, 0.26)], (x, 0.46, zb - 0.5), "z", "c_gm", 24)
        H.revolve("SpeakerCone", [(-0.02, 0.27), (-0.012, 0.22), (-0.006, 0.1), (-0.02, 0.08), (-0.035, 0.0)], (x, 0.46, zb - 0.5), "z", "c_bk", 24)
        R2 = lambda s, z, y0=1.1: [(x + u, y0 + v, z) for (u, v) in H.rrect(-0.36 * s, 0.36 * s, -0.24 * s, 0.24 * s, 0.03 * s, 2)]
        H.loft_rings("SpeakerHorn", [R2(1.0, zb - 0.49), R2(1.0, zb - 0.6), R2(0.92, zb - 0.6), R2(0.3, zb - 0.508)], "c_st")


class types_floor:
    """A face lying on the floor at depth z: what c_drape needs of a WF (a along x, y along z)."""
    axis, out = "x", 1

    def __init__(self, z):
        self.z = z

    def P(self, a, y, d):
        return (a, 0.016 + d, self.z - y)


def c_fallen():
    with clutter("FallenRoof", col=("hull", ("RoofChunk",)), separate=True):
        c_chunk((5.0, 0.35, 8.1), (1.0, 0.14, 0.8), "city_concrete", 1, yaw=14, pitch=16)
        c_chunk((6.3, 0.3, 9.0), (0.8, 0.14, 0.7), "city_concrete", 2, yaw=-22, roll=14)
        c_chunk((5.6, 0.62, 8.6), (0.7, 0.12, 0.6), "city_concrete", 3, yaw=40, pitch=-12)
    with H.sub((5.6, 0.62, 8.6), yaw=40, pitch=-12):      # the roofing still on it: gravel felt, torn back in two plies
        for (k, (a, b, mk)) in enumerate(((0.6, 0.5, "c_tar"), (0.43, 0.38, "c_soil"))):
            B = Batch("ChunkFelt")
            B.plate(lambda u, v, w: (u, 0.112 + w, v), [((a + 0.07 * H.N3((_c(t) * 3, k, _s(t) * 3), 1.3)) * max(-0.94, min(0.94, 1.25 * _c(t))), (b + 0.06 * H.N3((_s(t) * 3, k, _c(t) * 3), 1.7)) * max(-0.94, min(0.94, 1.25 * _s(t)))) for t in [2 * _pi * i / 26 for i in range(26)]], 0.0, 0.022 + 0.013 * k, mk, 0.004)
            B.done()
    r = rnd(8620)
    for (c, d) in (((4.7, 0.2, 7.9), (-1, 0.5, -0.5)), ((4.1, 0.35, 8.4), (-1, 0.7, 0.2)), ((7.0, 0.45, 8.9), (1, 0.6, 0.1)), ((6.8, 0.4, 9.5), (0.7, 0.8, 0.8)), ((5.85, 0.6, 8.85), (0.2, 1, 0.5))):
        p, d = Vector(c), Vector(d)
        q = p + d * r.uniform(0.25, 0.4)
        e = q + Vector((d.x * 0.1 + r.uniform(-0.2, 0.2), r.uniform(-0.05, 0.1), d.z * 0.1 + r.uniform(-0.2, 0.2)))
        H.sweep_tube("ChunkRebar", H.smooth_path([tuple(p), tuple(q), tuple(e)], 3), 0.011, "hstain", 6)
    # a roof truss came down with it: two pairs of angles, zigzag webs, gussets
    A0, A1 = Vector((4.0, 0.16, 9.75)), Vector((7.25, 1.45, 7.35))
    up = Vector((-0.28, 0.75, 0.6)).normalized() * 0.42
    for o in (Vector(), up):
        for s in (-1, 1):
            H.beam("TrussChord", A0 + o, A1 + o, H.l_poly(0.06 * s, 0.06, 0.008 * s if False else 0.008) if s > 0 else [(-x, y) for (x, y) in H.l_poly(0.06, 0.06)], (A1 - A0).cross(up), "hstain")
    n = 7
    for k in range(n):
        p, q = A0.lerp(A1, (k + 0.1) / n), A0.lerp(A1, (k + 0.9) / n)
        a, b = (p, q + up) if k % 2 == 0 else (p + up, q)
        sh = (A1 - A0).cross(up).normalized() * 0.0065      # let into the chords, not flush with them
        H.beam("TrussWeb", a + sh, b + sh, H.l_poly(0.035, 0.035, 0.009), (A1 - A0).cross(up), "hrust")


def c_booth_walls():
    """The booth's fireproof lining: enameled sheet steel with screwed joint straps, green below and
    cream above, a pipe rail of conduit to the projector, house rules for nitrate film."""
    r_ = lambda a, b, c, d, m=0.145: (a - m, b + m, c - m, d + m)
    win = [r_(2.2 - WIN_W, 2.2 + WIN_W, 5.0, 6.4)]
    port = [(5.3, 5.9, 4.9, 5.5)]
    seam = 5.62
    for (k, (W, a0, a1, holes)) in enumerate(((WF_F.inner(T), T, X1 - T, []), (WF("x", LZ, -1), T, X1 - T, port), (WF_W.inner(T), T, LZ, win), (WF_E.inner(T), T, LZ, win))):
        c_blocks("BoothSheet", W, a0 + 0.004, a1 - 0.004, 4.02, seam, holes, 1.05, 1.6, 8900 + k, lambda a, y, r: "c_gr2" if r.random() < 0.2 else "c_gr", 0.04, 0.07, 0.012, 0.005, False, None, 0.003)
        c_blocks("BoothSheet", W, a0 + 0.004, a1 - 0.004, seam, 7.68, holes, 1.05, 1.03, 8910 + k, lambda a, y, r: "c_tc2" if r.random() < 0.2 else "c_tc", 0.05, 0.07, 0.012, 0.005, False, None, 0.003)
        S_ = Batch("BoothStrap")
        holes = [(h[0] - 0.008, h[1] + 0.008, h[2] - 0.008, h[3] + 0.008) for h in holes]      # a strap stops short of the sheet's cut edge
        n = max(1, round((a1 - a0 - 0.008) / 1.05))
        for i in range(1, n):
            a = a0 + 0.004 + (a1 - a0 - 0.008) * i / n
            for (x0, x1, v0, v1) in rect_minus(a - 0.028, a + 0.028, 4.14, 7.64, holes + [(a0, a1, seam - 0.05, seam + 0.05)]):
                if x1 - x0 > 0.05:
                    S_.plate(W.P, [(x0, v0), (x1, v0), (x1, v1), (x0, v1)], 0.0, 0.02, "c_st", 0.004)
                    y = v0 + 0.1
                    while y < v1:
                        S_.plate(W.P, [(a + 0.011 * _c(t * _pi / 4), y + 0.011 * _s(t * _pi / 4)) for t in range(8)], 0.019, 0.028, "c_sd", 0.003)
                        y += 0.42
        for (x0, x1, v0, v1) in rect_minus(a0 + 0.03, a1 - 0.03, seam - 0.04, seam + 0.04, holes):
            S_.plate(W.P, [(x0, v0), (x1, v0), (x1, v1), (x0, v1)], 0.0, 0.03, "c_ox", 0.006)      # the belt over the joint
        for (x0, x1, v0, v1) in rect_minus(a0 + 0.03, a1 - 0.03, 4.013, 4.13, holes):
            S_.plate(W.P, [(x0, v0), (x1, v0), (x1, v1), (x0, v1)], 0.0, 0.034, "c_gm", 0.006)
        S_.done()
    W = WF("x", LZ, -1)
    for (s, y, h, mk) in (("NO SMOKING", 6.5, 0.2, "c_ox2"), ("THE FILM BURNS", 6.24, 0.11, "c_bk"), ("AND SO DO YOU", 6.06, 0.11, "c_bk")):
        c_text("BoothSay", W, s, 3.6, y, h, mk, 0.0, 0.034, bold=0.006)
    H.rb("BoothFuses", 6.9, 7.35, 5.75, 6.4, LZ - 0.13, LZ - 0.005, 0.012, "c_gm")      # the arc lamp's fuse box and its conduit
    H.rb("BoothFuseDoor", 6.93, 7.32, 5.79, 6.36, LZ - 0.142, LZ - 0.12, 0.006, "c_sd")
    H.tb("BoothSwitch", (7.36, 6.05, LZ - 0.07), (7.43, 6.2, LZ - 0.07), 0.012, "c_ox2", 10)
    H.sweep_tube("BoothConduit", H.smooth_path([(7.12, 5.77, LZ - 0.06), (7.12, 5.3, LZ - 0.06), (7.12, 4.3, LZ - 0.06), (6.9, 4.07, LZ - 0.14), (6.3, 4.06, 3.5), (5.97, 4.06, 3.4)], 5), 0.022, "c_st", 10)
    H.sweep_tube("BoothConduit", [(7.12, 6.38, LZ - 0.06), (7.12, 7.69, LZ - 0.06)], 0.022, "c_st", 10)


def c_booth():
    c_booth_walls()
    with clutter("Projector", col=("box", ("ProjectorStand", "Projector")), separate=True):
        H.rb("ProjectorStand", 5.2, 6.0, 4.04, 4.12, 2.9, 3.6, 0.015, "c_gm")
        H.loft_rings("ProjectorStand", [[(5.6 + u, y, 3.25 + v) for (u, v) in H.rrect(-a, a, -b, b, 0.05, 3)] for (y, a, b) in ((4.12, 0.3, 0.28), (4.2, 0.18, 0.18), (4.7, 0.16, 0.16), (4.84, 0.26, 0.4), (4.9, 0.26, 0.4))], "c_gr2")
        H.rb("Projector", 5.25, 5.95, 4.88, 5.4, 2.7, 3.2, 0.05, "c_sd")          # the lamphouse
        H.tb("Projector", (5.6, 5.38, 2.92), (5.6, 5.5, 2.92), 0.09, "c_st", 14)
        H.rb("Projector", 5.44, 5.76, 4.88, 5.46, 3.2, 3.7, 0.03, "c_gr2")        # the mechanism
    H.rb("ProjectorFoot", 5.25, 5.95, 4.012, 4.045, 2.95, 3.55, 0.006, "c_sd")
    H.revolve("ProjectorLens", [(0.0, 0.0), (0.0, 0.075), (0.1, 0.075), (0.11, 0.09), (0.2, 0.09), (0.22, 0.08), (0.22, 0.062), (0.17, 0.055), (0.17, 0.0)], (5.6, 5.2, 3.7), "z", "c_br", 20)
    for (y, z, s) in ((5.72, 3.3, 1), (4.62, 3.6, 1)):      # the reels, on their arms
        H.tb("ReelArm", (5.8, 5.2, 3.45), (5.8, y, z), 0.018, "c_st", 8)
        H.tb("ReelHub", (5.74, y, z), (5.9, y, z), 0.035, "c_ch", 12)
        for x in (5.83, 5.885):
            H.hoop("FilmReel", [(-0.003, 0.17), (-0.003, 0.22), (0.003, 0.22), (0.003, 0.17)], (x, y, z), "x", "c_ch", 22)
            for k in range(3):
                t = 2 * _pi * k / 3
                H.tb("ReelSpoke", (x, y, z), (x, y + 0.2 * _c(t), z + 0.2 * _s(t)), 0.009, "c_ch", 6)
        H.revolve("FilmRoll", [(0.0, 0.0), (0.0, 0.14), (0.04, 0.14), (0.04, 0.0)], (5.838, y, z), "x", "c_bk", 20)
    can = [(0.0, 0.0), (0.0, 0.19), (0.04, 0.196), (0.066, 0.19), (0.062, 0.0)]
    for k in range(5):
        H.revolve("FilmCan", can, (1.2 + 0.05 * (k % 2), 4.013 + 0.068 * k, 3.4), "y", "c_ch" if k != 2 else "c_or", 14)
    with clutter("BoothBench", col=("box", ("BoothBench",)), separate=True):
        H.rb("BoothBench", 8.0, 10.6, 5.0, 5.06, 3.75, LZ - 0.02, 0.01, "c_wl")
        H.rb("BoothBench", 8.05, 10.55, 4.04, 4.96, 3.8, LZ - 0.03, 0.012, "c_wd")
        for k in range(4):
            H.rb("BoothBench", 8.1 + 0.61 * k, 8.66 + 0.61 * k, 4.12, 4.9, 3.785, 3.81, 0.008, "c_wl")
    for x in (8.06, 10.46):
        H.rb("BoothBenchFoot", x, x + 0.08, 4.012, 4.045, 3.82, LZ - 0.08, 0.004, "c_sd")
    for k in range(5):
        H.revolve("FilmCan", can, (8.3 + 0.45 * k, 5.061, 3.96), "y", ("c_ch", "c_ch", "c_gr2")[k % 3], 14)


def c_roof():
    for (x, z) in ((2.0, 2.0), (9.0, 2.4), (2.2, 11.6), (9.2, 11.4)):      # turbine vents
        H.revolve("Vent", [(0.0, 0.2), (0.015, 0.2), (0.04, 0.12), (0.2, 0.1), (0.2, 0.0)], (x, ROOF, z), "y", "c_st", 18)
        B = Batch("VentTurbine")
        n = 12
        for k in range(n):
            t0, t1 = 2 * _pi * k / n, 2 * _pi * (k + 0.8) / n
            P_ = lambda t, q, y: (x + q * _c(t), ROOF + y, z + q * _s(t))
            m = (_c((t0 + t1) / 2), 0.2, _s((t0 + t1) / 2))
            for (q0, y0, q1, y1) in ((0.11, 0.19, 0.165, 0.27), (0.165, 0.27, 0.11, 0.36)):
                B.face([P_(t0, q0, y0), P_(t1, q0 - 0.02, y0), P_(t1, q1 - 0.02, y1), P_(t0, q1, y1)], "c_ch", m)
        B.done()
        H.revolve("VentCore", [(0.18, 0.0), (0.18, 0.085), (0.36, 0.085), (0.36, 0.115), (0.375, 0.1), (0.385, 0.0)], (x, ROOF, z), "y", "c_sd", 16)
    for (x, z) in ((0.8, 0.8), (10.4, 12.8), (0.8, 12.8)):
        H.hoop("Drain", [(0.0, 0.16), (0.012, 0.16), (0.016, 0.13), (0.0, 0.12)], (x, ROOF, z), "y", "c_sd", 18)
        H.revolve("DrainDome", [(0.0, 0.1), (0.05, 0.085), (0.08, 0.04), (0.085, 0.0)], (x, ROOF, z), "y", "c_gm", 12)
