# bookcase: the fire station's office shelf. Oak with a crown and a plinth; binders, ledgers and cloth-bound
# titles that lean on each other, one board sagging onto a stack of books that holds it up, a trophy for
# coming late, a toy engine with a wheel off. 1.5 x 1.8 x 0.6 m, front to -z.
# bk_book(), bk_row() and the case parts also serve bookcase_b.
exec(open(ROOT + "assets/source/interior/hand_py/wardrobe.py", encoding="utf-8").read(), globals())
COLORS.update(roles({"bk_oak": "wood", "bk_oak2": "cardboard", "bk_in": "wood_dk", "bk_gr": "wood_dk", "bk_dk": "soil", "bk_pg": "paper", "bk_gold": "brass", "bk_let": "wall_cream", "bk_blk": "black", "bk_ink": "navy", "bk_lab": "paper", "bk_st": "steel_lt",
                     "bk_c1": "red_dk", "bk_c2": "navy", "bk_c3": "green_deep", "bk_c4": "maroon", "bk_c5": "denim", "bk_c6": "caramel", "bk_c7": "trim_brown", "bk_c8": "gunmetal", "bk_c9": "wall_mustard", "bk_c10": "patina", "bk_red": "red", "bk_glass": "glass_paint", "bk_dust": "stone_dk"}))
FR = lambda z0: (lambda u, v, w: (-u, v, z0 - w))          # a front: u to the reader's right


def circ(u, v, ru, rv=None, n=12, a0=0.0):
    return [(u + ru * math.cos(a), v + (rv or ru) * math.sin(a)) for a in [2 * math.pi * (i + a0) / n for i in range(n)]]


def quad(u0, u1, v0, v1):
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def turned(base, prof, keys, sides=20, sharp=40, dent=None):
    """A turned piece in the sub() frame: prof [(y, r)], a paint for every step."""
    R = [[(max(r, 0.0004) * math.cos(a), y, max(r, 0.0004) * math.sin(a)) for a in [2 * math.pi * (i + 0.5) / sides for i in range(sides)]] for (y, r) in prof]
    if dent:
        R = [[dent(p) for p in r] for r in R]
    return bands(base, R, keys, sharp=sharp)


def printed(base, s, size, place, mk, res=1, bold=0.02):
    """Small lettering as print: its faces only, 3 mm proud (each far under what could flicker)."""
    o = text_mesh(base, s, size, place, 0.003, mk, bold, res=res)
    n = (Vector(V3(place(0, 0, 1))) - Vector(V3(place(0, 0, 0)))).normalized()
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.dot(n) < 0.35], context="FACES")
    bm.to_mesh(o.data)
    bm.free()
    return o


def bk_book(w, h, d, mk, title=None, ink="bk_gold", trim=(), tk="bk_gold", round_=0.008, size=None, flat=False, at_=0.52, t=0.0046):
    """A book standing in the sub() frame, its spine to -z at z 0: one cover (t thick) wrapped round a rounded
    back, the page block set in between. trim: [(from, to)] shares of the height painted tk."""
    n = 1 if flat else 5
    arc = lambda x, b: [(-x + 2 * x * i / n, 0.006 - b * (1 - (2 * i / n - 1) ** 2)) for i in range(n + 1)] if n > 1 else [(-x, 0.0), (x, 0.0)]
    out = [(-w / 2, d)] + arc(w / 2, round_) + [(w / 2, d)]
    inn = [(w / 2 - t, d)] + [(x, z + t) for (x, z) in arc(w / 2 - t, round_)][::-1] + [(-w / 2 + t, d)]
    ys, ks = [0.0], []
    for (a, b) in sorted(trim):
        if a > 0:
            ys.append(a * h)
            ks.append(mk)
        ys.append(b * h)
        ks.append(tk)
    if ys[-1] < h - 1e-6:
        ys.append(h)
        ks.append(mk)
    keys = sorted(set(ks + [mk, "bk_pg"]))
    bm = bmesh.new()
    R = [[bm.verts.new(V3((x, y, z))) for (x, z) in out] for y in ys]
    I = [[bm.verts.new(V3((x, y, z))) for (x, z) in inn] for y in (0.0, h)]
    for p, q, k in zip(R, R[1:], ks):
        for i in range(len(out) - 1):
            bm.faces.new((p[i], p[i + 1], q[i + 1], q[i])).material_index = keys.index(k)
    for i in range(len(inn) - 1):
        bm.faces.new((I[0][i], I[0][i + 1], I[1][i + 1], I[1][i])).material_index = keys.index(mk)
    bm.faces.new(R[0][::-1] + I[0][::-1]).material_index = keys.index(mk)
    bm.faces.new(R[-1] + I[1]).material_index = keys.index(mk)
    x, z0, z1 = w / 2 - t, 0.0085, d - 0.006              # the pages: head, tail and fore edge
    P_ = [[bm.verts.new(V3((sx * x, y, z))) for (sx, z) in ((-1, z0), (1, z0), (1, z1), (-1, z1))] for y in (0.0075, h - 0.0075)]
    for f in (P_[0][::-1], P_[1], (P_[0][2], P_[0][3], P_[1][3], P_[1][2])):
        bm.faces.new(f).material_index = keys.index("bk_pg")
    bm.normal_update()
    bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3], ngon_method="EAR_CLIP")
    obj_from("Book", bm, keys, sharp=35)
    if title:
        front = lambda x: (0.0 if flat else 0.006 - round_ * (1 - (2 * x / w) ** 2))
        s = min(size or min(0.026, w * 0.5), h * (0.56 if trim and trim[-1][0] < 0.9 else 0.72) / (0.85 * len(title)))
        printed("SpineText", title, s, lambda a, b, q: (-b, h * (0.5 if trim else at_) - a, front(b) - q), ink, bold=0.015)


def bk_binder(w, h, d, mk, text):
    """A ring binder: square back, finger hole, a label with the hand's writing."""
    bk_book(w, h, d, mk, flat=True)
    f = FR(0.0)
    drawn("BinderLabel", quad(-w * 0.34, w * 0.34, h * 0.42, h * 0.9), f, -0.001, 0.0064, "bk_lab", shapes=[("bk_c1", quad(-w * 0.34, w * 0.34, h * 0.84, h * 0.865))], b=0.0006)
    printed("BinderText", text, min(0.024, w * 0.4) if len(text) < 8 else 0.0155, lambda a, b, q: (-b, h * 0.63 - a, -0.0062 - q), "bk_ink", bold=0.015)
    hoop("FingerRing", [(0.001, 0.0095), (-0.0035, 0.0095), (-0.0035, 0.0145), (0.001, 0.0145)], (0, h * 0.2, 0), "z", "bk_st", 12)
    tb("FingerHole", (0, h * 0.2, 0.003), (0, h * 0.2, -0.0015), 0.0105, "bk_blk", 12)


def bk_row(u, y, z, items, yf=None, gap=0.0012):
    """Stands books side by side from u (to the reader's right). Each item: dict(w, h, d, mk, ..., lean=degrees to
    the left onto the one before, skip=space before it, binder=text, dz=pushed back). yf(u) -> (y, slope) for a
    board that isn't level. Returns where the row ends."""
    last_h, prev = 0.3, 0.0
    for it in items:
        it = dict(it)
        lean, skip, dz, b = it.pop("lean", 0.0), it.pop("skip", 0.0), it.pop("dz", 0.0), it.pop("binder", None)
        u += skip
        w, h = it["w"], it["h"]
        q = math.radians(lean)
        if lean and abs(lean - prev) > 0.1:
            u += min(h * math.sin(q), last_h * math.tan(q)) + 0.001
        yy, sl = yf(u + w / 2) if yf else (y, 0.0)
        with sub((-(u if lean else u + w / 2), yy, z + dz), roll=-lean - math.degrees(math.atan(sl))):
            with sub((-w / 2 if lean else 0.0, 0.0004, 0)):
                bk_binder(w, h, it["d"], it["mk"], b) if b else bk_book(**it)
        u += (w / math.cos(q) if lean else w) + gap
        last_h, prev = h, lean
    return u


def bk_stack(u, y, z, items):
    """Books lying flat on each other, spines to the front: (thick, h, d, mk, title, yaw, shift, more)."""
    for (w, h, d, mk, title, yaw, sh, kw) in items:
        with sub((-(u + sh), y + w / 2, z), yaw=yaw):
            with sub((-h / 2, 0, 0), roll=-90):
                bk_book(w, h, d, mk, title, t=0.0058, **kw)
        y += w + 0.0008
    return y


def bk_board(y, seed, mk="bk_oak", X=0.69, zf=-0.25, zb=0.262, t=0.026, sag=None, gk="bk_gr", extra=()):
    """A shelf board with an eased front edge; sag(u): how far it hangs at u."""
    n = 16 if sag else 1
    sec = [(zf + 0.004, -t), (zf, -t + 0.004), (zf, -0.004), (zf + 0.004, 0.0), (zb, 0.0), (zb, -t)]
    f = sag or (lambda u: 0.0)
    o = loft_rings("ShelfBoard", [[(-u, y - f(u) + b, a) for (a, b) in sec] for u in [-X + 2 * X * i / n for i in range(n + 1)]], mk, sharp=30)
    if not sag:                                                # its top is drawn on instead
        noback(o, (0, 1, 0))
        gr = grain(zf + 0.03, zb - 0.1, -X + 0.04, X - 0.04, 5, seed, gk, 0.005, 0.15, 0.4, flat=True) if gk else []
        drawn("ShelfTop", quad(-X, X, zf + 0.004, zb), lambda u, v, w: (-u, y + w, v), -0.004, 0.0, mk, shapes=gr + list(extra), b=0.0)


def bookcase():
    at()
    W, ZF, ZB = 0.722, -0.262, 0.287
    hull_case(W, 0.05, 1.765, ZF, ZB, 0.034, "bk_oak", "bk_in", r=0.004)
    plan = lambda o: [(-W - o, ZB), (-W - o, ZF - o + 0.008), (-W - o + 0.008, ZF - o), (W + o - 0.008, ZF - o), (W + o, ZF - o + 0.008), (W + o, ZB)]
    run = lambda base, prof: bands(base, [[(x, y, z) for (x, z) in plan(o)] for (o, y) in prof], ["bk_oak"] * (len(prof) - 1), cap=(False, True), sharp=28)
    run("Plinth", [(0.022, 0.0), (0.024, 0.004), (0.024, 0.075), (0.02, 0.081), (0.014, 0.086), (0.008, 0.096), (0.001, 0.099)])
    run("Crown", [(0.001, 1.7), (0.006, 1.7), (0.009, 1.706), (0.009, 1.722), (0.016, 1.727), (0.018, 1.74), (0.027, 1.754), (0.034, 1.76), (0.036, 1.765), (0.036, 1.786), (0.032, 1.791), (0.02, 1.793)])
    for s in (-1, 1):       # sides: a frame round a sunk panel
        pl = lambda u, v, w, s=s: (s * (W + w), v, u)
        hole = quad(-0.17, 0.2, 0.24, 1.58)
        wr = grain(ZF + 0.02, -0.185, 0.14, 1.66, 2, 5 + s, "bk_gr", 0.005, 0.15, 0.4) + grain(0.215, 0.27, 0.14, 1.66, 2, 8 + s, "bk_gr", 0.005, 0.15, 0.4)
        drawn("SideFrame", quad(ZF + 0.008, ZB - 0.003, 0.104, 1.696), pl, -0.001, 0.0165, "bk_oak", holes=[hole[::-1]], shapes=wr + [("bk_oak2", blob(ZF + 0.01, 0.6, 0.014, 0.07, 3 + s))], b=0.003)
        drawn("SidePanel", quad(-0.172, 0.202, 0.238, 1.582), pl, -0.001, 0.0065, "bk_oak2", shapes=grain(-0.15, 0.18, 0.28, 1.54, 8, 21 + s, "bk_oak", 0.007, 0.15, 0.45), b=0.0005)
    # front stiles: a fluted strip each, knocked at the foot
    f = FR(ZF)
    for s in (-1, 1):
        a, b = sorted((s * 0.7215, s * 0.689))
        sh = [("bk_gr", quad(m - 0.0022, m + 0.0022, 0.2, 1.6)) for m in (s * 0.7125, s * 0.705, s * 0.6975)] + [("bk_oak2", blob(s * 0.72, 0.42 if s > 0 else 1.1, 0.016, 0.05, 11 + s)), ("bk_oak2", blob(s * 0.69, 0.13, 0.014, 0.04, 14 + s))]
        drawn("Stile", quad(a, b, 0.1, 1.699), f, -0.001, 0.0065, "bk_oak", shapes=sh, b=0.002)
    for i in range(8):      # tongue-and-groove back
        u0 = -0.688 + 0.172 * i
        drawn("BackPlank", quad(u0 + 0.0015, u0 + 0.1705, 0.084, 1.73), FR(0.2665), -0.006, 0.0, "bk_in", shapes=grain(u0 + 0.02, u0 + 0.15, 0.15, 1.7, 4, 40 + i, "bk_dk", 0.005, 0.08, 0.25), b=0.003)
    for i in range(5):      # and the rough boards behind it
        u0 = -0.715 + 0.286 * i
        drawn("RearPlank", quad(u0 + 0.002, u0 + 0.284, 0.06, 1.69), lambda u, v, w: (u, v, ZB + w), -0.002, 0.0065, "bk_in", b=0.003)
    # --- boards ------------------------------------------------------------------------------------------------------
    T = (0.115, 0.462, 0.805, 1.14, 1.462)
    bk_board(T[0], 1)
    bk_board(T[1], 2)
    sag = lambda u: 0.062 * max(0.0, 1 - (u / 0.69) ** 2)
    bk_board(T[2], 3, sag=sag)
    bk_board(T[3], 4)
    bk_board(T[4], 5)
    for y in (T[1], T[2], T[3], T[4]):                           # cleats they rest on
        for s in (-1, 1):
            rb("Cleat", min(s * 0.698, s * 0.672), max(s * 0.698, s * 0.672), y - 0.046, y - 0.025, -0.225, 0.25, 0.0, "bk_in")
    Z = -0.2
    B = dict
    GB = ((0.1, 0.115), (0.14, 0.155), (0.84, 0.855), (0.88, 0.895))       # gilt lines
    RB_ = ((0.12, 0.2), (0.8, 0.88))
    # bottom: the binders, and two ledgers
    bk_row(-0.665, T[0], Z, [
        B(w=0.068, h=0.295, d=0.25, mk="bk_c8", binder="FIRES"), B(w=0.068, h=0.295, d=0.25, mk="bk_c8", binder="MORE FIRES"), B(w=0.075, h=0.295, d=0.25, mk="bk_c2", binder="BILLS"),
        B(w=0.05, h=0.295, d=0.25, mk="bk_c1", binder="EXCUSES", lean=9), B(w=0.068, h=0.295, d=0.25, mk="bk_c8", binder="CATS", lean=9)])
    bk_stack(0.13, T[0], Z - 0.005, [(0.05, 0.31, 0.24, "bk_c4", "PAYDAY LEDGER", 4, 0.0, B(trim=RB_, size=0.02, round_=0.012)), (0.044, 0.3, 0.23, "bk_c3", "CHILI RECIPES", -5, 0.01, B(trim=RB_, size=0.019, round_=0.011)), (0.03, 0.25, 0.2, "bk_c9", "KNOTS", 11, -0.01, B(ink="bk_ink"))])
    bk_row(0.33, T[0], Z, [B(w=0.055, h=0.28, d=0.22, mk="bk_c3", title="LOG 1", trim=RB_), B(w=0.055, h=0.28, d=0.22, mk="bk_c3", title="LOG 2", trim=RB_), B(w=0.055, h=0.28, d=0.22, mk="bk_c3", title="LOG 4", trim=RB_, dz=-0.02),
                              B(w=0.068, h=0.295, d=0.25, mk="bk_c5", binder="LOST LOG"), B(w=0.04, h=0.27, d=0.2, mk="bk_c1", title="RULES", trim=GB, lean=5)])
    # second: books either side of the stack that carries the board above
    bk_row(-0.665, T[1], Z, [B(w=0.045, h=0.25, d=0.2, mk="bk_c1", title="SMOKE SIGNALS", trim=GB, size=0.018), B(w=0.034, h=0.235, d=0.19, mk="bk_c9", title="MILD BURNS", ink="bk_c1"), B(w=0.05, h=0.262, d=0.2, mk="bk_c2", title="LADDERS", trim=RB_, round_=0.011),
                                B(w=0.028, h=0.22, d=0.17, mk="bk_c6", title="HOSE WHO", ink="bk_blk"), B(w=0.04, h=0.245, d=0.19, mk="bk_c3", title="STOP DROP NAP", trim=GB, size=0.0165), B(w=0.036, h=0.24, d=0.18, mk="bk_c7", title="ASH", lean=13), B(w=0.032, h=0.225, d=0.18, mk="bk_c10", title="EMBERS", ink="bk_let", lean=13)])
    top = bk_stack(0.07, T[1], Z - 0.012, [(0.052, 0.33, 0.25, "bk_c4", "FIRE: A HOT TAKE", -3, 0.0, B(trim=RB_, size=0.02, round_=0.012)), (0.045, 0.3, 0.24, "bk_c2", "ATLAS OF POLES", 4, 0.01, B(trim=GB, size=0.019)), (0.04, 0.31, 0.22, "bk_c6", "DOGS WITH SPOTS", -5, -0.01, B(ink="bk_blk", size=0.02)),
                                         (0.05, 0.28, 0.23, "bk_c3", "TALL TREES", 2, 0.0, B(trim=RB_, size=0.022, round_=0.011)), (0.034, 0.27, 0.2, "bk_c1", "TALLER CATS", -4, 0.01, B(size=0.018))])
    under = T[2] - sag(0.07) - 0.026
    if under > top + 0.006:                                     # the last one fills what is left
        with sub((-0.065, (top + under) / 2, Z + 0.01), yaw=5):
            with sub((-0.12, 0, 0), roll=-90):
                bk_book(under - top - 0.0008, 0.24, 0.18, "bk_c9", t=0.0058)
    bk_row(0.3, T[1], Z, [B(w=0.05, h=0.27, d=0.21, mk="bk_c5", title="WATER VOL 1", trim=GB, size=0.021), B(w=0.05, h=0.27, d=0.21, mk="bk_c5", title="WATER VOL 2", trim=GB, size=0.021), B(w=0.03, h=0.23, d=0.18, mk="bk_c1", title="OOPS", ink="bk_let"), B(w=0.042, h=0.255, d=0.2, mk="bk_c8", title="SOOT", trim=GB, lean=11), B(w=0.036, h=0.24, d=0.18, mk="bk_c9", title="SIRENS", ink="bk_c4", lean=11)])
    # third: the sagging board, everything sliding to its middle
    yf = lambda q: (T[2] - sag(q), 0.062 * 2 * q / 0.69 ** 2)
    L3 = [("bk_c7", 0.045, 0.25, "SLIDE RULES", GB), ("bk_c1", 0.034, 0.27, "POLE POSITION", ()), ("bk_c2", 0.052, 0.262, "BRASS", RB_), ("bk_c9", 0.03, 0.225, "DRILLS", ()), ("bk_c3", 0.042, 0.28, "HYDRANTS I MET", GB), ("bk_c4", 0.05, 0.265, "BOOTS", RB_), ("bk_c6", 0.028, 0.23, "MUSTACHES", ()), ("bk_c8", 0.046, 0.275, "NIGHT SHIFT", GB),
          ("bk_c5", 0.038, 0.25, "BUCKETS", ()), ("bk_c3", 0.048, 0.285, "AXES", RB_), ("bk_c1", 0.044, 0.265, "HOT SOUP", GB), ("bk_c10", 0.028, 0.22, "NAPS", ()), ("bk_c2", 0.05, 0.27, "BELLS", RB_), ("bk_c7", 0.036, 0.245, "DOORS", ())]
    bk_row(-0.5, 0, Z, [B(w=w, h=h, d=0.2, mk=k, title=t, trim=tr, size=min(0.024, w * 0.5, 0.22 * h / max(3, len(t)) * 3.1), ink="bk_gold" if k not in ("bk_c9", "bk_c6", "bk_c10") else "bk_ink", dz=(0.0, 0.012, -0.006)[i % 3], skip=0.12 if i == 8 else 0.0) for i, (k, w, h, t, tr) in enumerate(L3)], yf=yf, gap=0.004)
    # fourth: the toy engine, a mug, a few manuals
    y = T[3]
    with sub((0.36, y, -0.14), yaw=-11):
        red, R0 = "bk_red", 0.031
        with sub((0, 0, 0), roll=2.6):                          # down on the corner that lost its wheel
            side = lambda u, v, w: (-u, v, -0.05 - w)
            prof = [(-0.2, 0.034), (0.2, 0.034), (0.206, 0.04), (0.206, 0.075), (0.2, 0.084), (0.188, 0.088), (0.178, 0.13), (0.168, 0.138), (0.075, 0.138), (0.068, 0.13), (0.068, 0.098), (-0.2, 0.098), (-0.206, 0.092), (-0.206, 0.04)]
            win = [quad(0.085, 0.12, 0.094, 0.126), [(0.129, 0.094), (0.172, 0.094), (0.165, 0.126), (0.129, 0.126)]]
            arch = lambda c: [(c + 0.037 * math.cos(a), 0.034 + 0.031 * math.sin(a)) for a in [math.pi * i / 10 for i in range(11)]]
            lk = [("bk_gold", quad(-0.2, 0.2, 0.0705, 0.0745)), ("bk_blk", arch(0.128)), ("bk_blk", arch(-0.118))] + [("bk_st", quad(-0.19 + 0.078 * i, -0.125 + 0.078 * i, 0.079, 0.0935)) for i in range(3)]
            drawn("ToyBody", prof, side, -0.1, 0.0, red, shapes=[("bk_glass", w) for w in win] + lk, b=0.004, back=True)
            fz = lambda u, v, w: (-0.185 - w + 0.23 * (v - 0.11), v, u)
            drawn("ToyWindshield", quad(-0.038, 0.038, 0.095, 0.127), fz, -0.004, 0.0062, "bk_glass", b=0.0008)
            rb("ToyBumper", -0.217, -0.2, 0.034, 0.05, -0.052, 0.052, 0.004, "bk_st")
            for z in (-0.034, 0.034):
                tb("ToyLamp", (-0.2, 0.064, z), (-0.2135, 0.064, z), 0.0105, "bk_gold", 12)
            drawn("ToyGrille", quad(-0.02, 0.02, 0.054, 0.075), lambda u, v, w: (-0.206 - w, v, u), -0.001, 0.0062, "bk_st", b=0.0008)
            for i, (x, z) in enumerate(((-0.128, -0.041), (0.118, -0.041), (-0.128, 0.041), (0.118, 0.041))):
                if i == 0:
                    tb("ToyAxle", (x, R0, -0.03), (x, R0, -0.058), 0.0045, "bk_st", 8)
                    continue
                s = -1 if z < 0 else 1
                revolve("ToyWheel", [(0.0, 0), (0.0, R0 - 0.003), (s * 0.004, R0), (s * 0.016, R0), (s * 0.02, R0 - 0.004), (s * 0.02, R0 * 0.62), (s * 0.017, R0 * 0.58), (s * 0.017, 0.0)], (x, R0, z), "z", "bk_blk", 18)
                revolve("ToyHub", [(s * 0.012, 0), (s * 0.012, R0 * 0.54), (s * 0.0235, R0 * 0.48), (s * 0.026, 0.0)], (x, R0, z), "z", "bk_gold", 14)
            for z in (-0.021, 0.021):                            # its ladder, run out a little over the cab
                tb("ToyLadder", (0.19, 0.114, z), (-0.17, 0.152, z), 0.0038, "bk_st", 6)
            for i in range(9):
                q = (i + 0.5) / 9
                tb("ToyRung", (0.19 - 0.36 * q, 0.114 + 0.038 * q, -0.021), (0.19 - 0.36 * q, 0.114 + 0.038 * q, 0.021), 0.0028, "bk_st", 5)
            rb("ToyRest", 0.12, 0.135, 0.095, 0.122, -0.027, 0.027, 0.002, "bk_gold")
            rb("ToyRest", -0.145, -0.13, 0.135, 0.15, -0.027, 0.027, 0.002, "bk_gold")
    with sub((0.135, y + 0.0005, -0.2), yaw=20):                # the wheel, lying in front
        turned("ToyWheel", [(0.0, 0.028), (0.003, 0.031), (0.016, 0.031), (0.02, 0.027), (0.02, 0.019), (0.017, 0.018)], ["bk_blk"] * 5, 18)
        turned("ToyHub", [(0.012, 0.0167), (0.0235, 0.015), (0.026, 0.005)], ["bk_gold"] * 2, 14)
    with sub((-0.02, y, -0.13), yaw=12):                        # the chief's mug
        turned("Mug", [(0.0, 0.036), (0.004, 0.041), (0.094, 0.042), (0.098, 0.04), (0.096, 0.036), (0.07, 0.035), (0.07, 0.0)], ["bk_lab"] * 5 + ["bk_dk"], 22)
        sweep_tube("MugEar", smooth_path([(0.037, 0.078, 0), (0.06, 0.08, 0), (0.071, 0.06, 0), (0.063, 0.032, 0), (0.037, 0.024, 0)], 3), 0.0062, "bk_lab", 8)
        mg = lambda a, b, w: (-(0.0412 + w) * math.sin(a / 0.0415), b, -(0.0412 + w) * math.cos(a / 0.0415))
        printed("MugText", "BOSS", 0.017, lambda a, b, w: mg(a, 0.058 + b, w), "bk_c1")
        printed("MugText", "ISH", 0.013, lambda a, b, w: mg(a, 0.035 + b, w), "bk_c1")
    bk_row(0.2, y, Z, [B(w=0.068, h=0.28, d=0.24, mk="bk_c1", binder="TAXES"), B(w=0.068, h=0.28, d=0.24, mk="bk_c1", binder="TAXES?"), B(w=0.03, h=0.22, d=0.17, mk="bk_c9", title="CROSSWORDS", ink="bk_ink"), B(w=0.04, h=0.25, d=0.2, mk="bk_c2", title="MAPS", trim=GB, lean=16), B(w=0.026, h=0.21, d=0.17, mk="bk_c10", title="BINGO", ink="bk_let", lean=16), B(w=0.048, h=0.26, d=0.2, mk="bk_c7", title="WILLS", trim=RB_, lean=16)])
    # top: old volumes, the trophy, a photograph
    y = T[4]
    bk_row(-0.665, y, Z, [B(w=0.05, h=0.225, d=0.18, mk="bk_c4", title="A TO F", trim=RB_), B(w=0.05, h=0.225, d=0.18, mk="bk_c4", title="F TO F", trim=RB_), B(w=0.05, h=0.225, d=0.18, mk="bk_c4", title="F TO Z", trim=RB_, dz=-0.015), B(w=0.034, h=0.2, d=0.16, mk="bk_c5", title="POEMS", lean=20)])
    with sub((-0.2, y, -0.1), yaw=-8):
        rb("TrophyFoot", -0.055, 0.055, 0.0, 0.045, -0.055, 0.055, 0.004, "bk_dk")
        turned("Trophy", [(0.04, 0.04), (0.052, 0.038), (0.06, 0.018), (0.078, 0.011), (0.088, 0.017), (0.095, 0.011), (0.102, 0.016), (0.116, 0.037), (0.145, 0.051), (0.2, 0.057), (0.206, 0.06), (0.209, 0.058), (0.2, 0.053), (0.15, 0.045), (0.13, 0.0)], ["bk_gold"] * 14, 26, sharp=60)
        for s in (-1, 1):
            sweep_tube("TrophyEar", smooth_path([(s * 0.05, 0.192, 0), (s * 0.077, 0.205, 0), (s * 0.095, 0.186, 0), (s * 0.085, 0.15, 0), (s * 0.06, 0.132, 0), (s * 0.04, 0.122, 0)], 3), 0.0052, "bk_gold", 8)
        pf = FR(-0.055)
        drawn("TrophyPlate", quad(-0.046, 0.046, 0.008, 0.037), pf, -0.001, 0.0062, "bk_gold", b=0.0008)
        text_mesh("TrophyText", "LAST PLACE", 0.0105, lambda a, b, w: pf(a, 0.0225 + b, 0.006 + w), 0.003, "bk_blk", 0.02, res=1)
        ct = lambda a, b, w: (-(0.0535 + w + b * 0.12) * math.sin(a / 0.055), 0.168 + b, -(0.0535 + w + b * 0.12) * math.cos(a / 0.055))
        text_mesh("TrophyText", "8TH", 0.026, ct, 0.0035, "bk_c7", 0.02, res=1)
    with sub((0.14, y + 0.001, -0.06), yaw=10, pitch=11):        # the crew, framed
        fr_ = FR(0.0)
        pic = [("bk_c10", quad(-0.075, 0.075, 0.02, 0.15)), ("bk_c9", quad(-0.075, 0.075, 0.02, 0.06))]
        for i, (a, k) in enumerate(((-0.048, "bk_c1"), (-0.016, "bk_c2"), (0.016, "bk_c1"), (0.048, "bk_c2"))):
            hh = 0.1 + 0.008 * ((i * 7) % 3)
            pic += [(k, [(a - 0.013, 0.03), (a + 0.013, 0.03), (a + 0.011, hh - 0.012), (a - 0.011, hh - 0.012)]), ("bk_oak2", circ(a, hh, 0.011, n=10)), ("bk_blk", [(a - 0.015, hh + 0.005), (a + 0.015, hh + 0.005), (a + 0.008, hh + 0.016), (a - 0.008, hh + 0.016)])]
        drawn("Photo", quad(-0.082, 0.082, 0.012, 0.158), fr_, -0.0065, -0.002, "bk_lab", shapes=pic, b=0.0005, back=True)
        frame_ring("PhotoFrame", rrect(-0.092, 0.092, 0.0, 0.17, 0.004, 2), fr_, -0.014, 0.007, 0.0135, "bk_gold", grip=0.0)
        bx("PhotoLeg", (0, 0.068, 0.034), (0.012, 0.075, 0.002), "bk_blk", pitch=22)
    bk_row(0.36, y, Z, [B(w=0.04, h=0.22, d=0.18, mk="bk_c3", title="WIT", trim=GB), B(w=0.032, h=0.205, d=0.17, mk="bk_c1", title="SPARE KEYS", ink="bk_let"), B(w=0.044, h=0.23, d=0.18, mk="bk_c8", title="GRUDGES", trim=GB), B(w=0.036, h=0.21, d=0.17, mk="bk_c6", title="SNACKS", ink="bk_blk", lean=14), B(w=0.03, h=0.2, d=0.16, mk="bk_c2", title="TIES", lean=14)])
    colbox(0, -0.75, 0.75, 0.0, 1.8, -0.3, 0.3)
