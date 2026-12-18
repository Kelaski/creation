# wardrobe_c: the armoire in the flats over the laundromat, somebody's grandmother's. Dark carved wood on
# bun feet: turned corner columns, an arched panel, an oval mirror cracked across on the door that won't
# stay shut, a scallop shell over them; clothes inside, a sleeve shut in the drawer, a strapped suitcase
# and a hat box on top. 1.6 x 2.0 x 0.6 m (2.2 with the luggage), front to -z. The tools are wardrobe.py's.
exec(open(ROOT + "assets/source/interior/hand_py/wardrobe.py", encoding="utf-8").read(), globals())
COLORS.update(roles({"wc_w": "soil", "wc_dk": "gunmetal", "wc_p": "wood_dk", "wc_pg": "soil", "wc_lt": "wood", "wc_in": "soil", "wc_mir": "glass_paint", "wc_mir2": "wall_sky", "wc_br": "brass", "wc_crk": "gunmetal", "wc_g1": "maroon", "wc_g2": "green_deep", "wc_g3": "denim", "wc_g4": "wall_mustard",
                     "wc_case": "rust", "wc_case2": "trim_brown", "wc_st1": "sky", "wc_st2": "amber", "wc_hat": "wall_mauve", "wc_hat2": "maroon", "wc_lace": "paper"}))


def wc_arch(u0, u1, v0, v1, rise, n=12):
    c, h = (u0 + u1) / 2, (u1 - u0) / 2
    return [(u0, v0), (u1, v0)] + [(c + h * math.cos(a), v1 - rise + rise * math.sin(a)) for a in [math.pi * i / n for i in range(n + 1)]]


def wc_oval(cu, cv, ru, rv, n=32):
    return [(cu + ru * math.cos(a), cv + rv * math.sin(a)) for a in [2 * math.pi * i / n for i in range(n)]]


def wc_front(o, place):
    """Turns an open skin so that it looks out of place()'s plane."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    want = Vector(V3(place(0, 0, 1))) - Vector(V3(place(0, 0, 0)))
    if sum(f.normal.dot(want) * f.calc_area() for f in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bm.to_mesh(o.data)
    bm.free()
    return o


def wc_inset(poly, d):
    """offset2d with true corners (the runs stay parallel)."""
    out, n = [], len(poly)
    for i in range(n):
        a, b, c = Vector(poly[i - 1]), Vector(poly[i]), Vector(poly[(i + 1) % n])
        e, f = (b - a).normalized(), (c - b).normalized()
        p, q = Vector((-e.y, e.x)), Vector((-f.y, f.x))
        out.append(tuple(b + (p + q) / (1 + max(-0.4, p.dot(q))) * d))
    return out


def wc_mold(base, poly, place, prof, mk):
    """A molding run round an outline: prof [(in from the outline, height)]."""
    return wc_front(bands(base, [[place(u, v, w) for (u, v) in wc_inset(poly, i)] for (i, w) in prof], [mk] * (len(prof) - 1), cap=(False, False), sharp=55), place)


def wc_shell(place, r, mk, ribs=9):
    """A carved scallop shell, its ribs fanning up from a knob."""
    nA, nR, R = ribs * 4, 5, []
    for j in range(nR + 1):
        q = 0.12 + 0.88 * j / nR
        row = []
        for i in range(nA + 1):
            a = math.radians(-18 + 216 * i / nA)
            k = abs(math.sin(math.pi * ribs * i / nA)) ** 0.7
            rr = r * q * (1 + 0.07 * k * q)
            row.append(place(rr * math.cos(a), rr * math.sin(a), -0.004 if i in (0, nA) or j == nR else 0.011 + 0.024 * math.sin(math.pi * min(1.0, q * 0.82)) * (0.35 + 0.65 * k)))
        R.append(row)
    wc_front(obj_from("Shell", skin(R, closed=False), [mk], sharp=60), place)


def wc_scroll(place, s, mk):
    """Acanthus running out from the shell: a waving stem, leaves either side, a curl at its end."""
    P_ = [(0.07 + 0.36 * i / 14, 0.013 * math.sin(i / 14 * 9.0)) for i in range(15)]
    e = P_[-1]
    P_ += [(e[0] + 0.02 * math.sin(a), e[1] + 0.02 - 0.02 * math.cos(a)) for a in (0.7, 1.5, 2.3, 3.1, 3.9, 4.7)]
    m, R = len(P_) - 1, []
    for i, (u, v) in enumerate(P_):
        r = 0.0105 * (1 - 0.5 * i / m)
        d = (Vector(P_[min(m, i + 1)]) - Vector(P_[max(0, i - 1)])).normalized()
        R.append([place(s * (u - d.y * r * x), v + d.x * r * x, w * r * 1.3 - 0.001) for (x, w) in ((-1, 0), (-0.6, 0.8), (0, 1.1), (0.6, 0.8), (1, 0))])
    loft_rings("Scroll", R, mk, sharp=70)
    for (t, up, ln) in ((1, 1, 0.07), (3, -1, 0.07), (6, 1, 0.07), (8, -1, 0.062), (11, 1, 0.055), (12, -1, 0.05)):
        (u, v), L = P_[t], []
        for i in range(5):
            q = i / 4
            w = 0.013 * math.sin(math.pi * min(0.97, 0.15 + q * 0.85)) + 0.0008
            (x, y) = (u + ln * q * 0.85, v + up * (0.004 + ln * 0.42 * math.sin(q * 1.9)))
            L.append([place(s * (x - w * 0.5 * up), y + w * 0.8, -0.001), place(s * x, y, 0.014 * (1 - q * 0.5)), place(s * (x + w * 0.5 * up), y - w * 0.8, -0.001)])
        loft_rings("Acanthus", L, mk, sharp=80)


def wardrobe_c():
    at()
    W, ZF, ZB = 0.735, -0.245, 0.285
    F = lambda z0: (lambda u, v, w: (-u, v, z0 - w))
    for x in (-0.685, 0.685):
        for z in (-0.2, 0.215):
            revolve("Bun", [(0.0, 0.0), (0.0, 0.034), (0.008, 0.043), (0.026, 0.061), (0.046, 0.066), (0.066, 0.058), (0.08, 0.04), (0.086, 0.034), (0.1, 0.034), (0.1, 0.0)], (x, 0, z), "y", "wc_w", 12, sharp=50)
    hull_case(W, 0.13, 1.88, ZF, ZB, 0.03, "wc_w", "wc_in", r=0.004)
    plan = lambda o: [(-W - o, ZB), (-W - o, ZF - o + 0.008), (-W - o + 0.008, ZF - o), (W + o - 0.008, ZF - o), (W + o, ZF - o + 0.008), (W + o, ZB)]
    run = lambda base, prof: loft_rings(base, [[(x, y, z) for (x, z) in plan(o)] for (o, y) in prof], "wc_w", sharp=28)
    run("Plinth", [(0.02, 0.094), (0.047, 0.094), (0.05, 0.098), (0.05, 0.128), (0.043, 0.133), (0.04, 0.142), (0.026, 0.152), (0.02, 0.165), (0.008, 0.168), (0.002, 0.168)])
    crown = [(o, y) for (o, y) in ((0.0, 1.845), (0.008, 1.845), (0.012, 1.852), (0.012, 1.868), (0.021, 1.872), (0.021, 1.895), (0.026, 1.9), (0.03, 1.915), (0.042, 1.932), (0.058, 1.944), (0.061, 1.95), (0.061, 1.972), (0.056, 1.977), (0.045, 1.985), (0.03, 1.985))]
    bands("Cornice", [[(x, y, z) for (x, z) in plan(o)] for (o, y) in crown], ["wc_w"] * (len(crown) - 1), cap=(False, True), sharp=28)
    for i in range(30):       # dentils under the cornice
        x = -0.705 + 1.41 * i / 29
        rb("Dentil", x - 0.0135, x + 0.0135, 1.873, 1.8955, ZF - 0.034, ZF - 0.012, 0.0, "wc_lt" if i in (4, 5, 17) else "wc_w")
    for s in (-1, 1):       # the sides: a framed panel each
        pl = lambda u, v, w: (s * (W + w), v, u)
        po = [(-0.17, 0.26), (0.21, 0.26), (0.21, 1.76), (-0.17, 1.76)]
        wc_mold("SideMold", po, pl, [(0.0, -0.001), (0.0, 0.009), (0.006, 0.0125), (0.014, 0.011), (0.02, 0.0035), (0.026, -0.001)], "wc_w")
        drawn("SidePanel", wc_inset(po, 0.034), pl, -0.001, 0.0075, "wc_p", shapes=grain(-0.13, 0.17, 0.31, 1.71, 8, 21 + s, "wc_pg", 0.006), b=0.004)
        c = (s * 0.7, 0, ZF - 0.012)          # a turned column on each front corner
        prof = [(0.17, 0.0), (0.17, 0.03), (0.2, 0.03), (0.205, 0.023), (0.22, 0.029), (0.235, 0.023), (0.25, 0.017), (0.275, 0.026), (0.4, 0.0285), (0.5, 0.022), (0.515, 0.027), (0.53, 0.022)]
        prof += [(0.56, 0.018), (1.5, 0.016), (1.53, 0.022), (1.545, 0.027), (1.56, 0.022), (1.58, 0.017), (1.66, 0.026), (1.7, 0.029), (1.715, 0.023), (1.73, 0.03), (1.8455, 0.03), (1.8455, 0.0)]
        revolve("Column", prof, c, "y", "wc_w", 10, sharp=45)
        for k in range(3):      # rope twist round its middle
            T_ = [2 * math.pi * (k / 3 + i / 7 * s) for i in range(25)]
            sweep_tube("Twist", [(c[0] + 0.0135 * math.cos(a), 0.55 + 0.97 * i / 24, c[2] + 0.0135 * math.sin(a)) for i, a in enumerate(T_)], 0.0115, "wc_w", 4)
    # --- the drawer, not quite shut on a sleeve
    rb("Rail", -0.71, 0.71, 0.407, 0.43, ZF - 0.003, 0.27, 0.0, "wc_w")
    f = F(ZF - 0.038)
    wear_ = [("wc_lt", blob(0.2, 0.173, 0.1, 0.012, 3)), ("wc_lt", blob(-0.668, 0.397, 0.016, 0.03, 4))]
    drawn("DrawerFront", rrect(-0.668, 0.668, 0.172, 0.403, 0.004, 1), f, -0.022, 0.0, "wc_p", shapes=grain(0.2, 0.38, -0.64, 0.64, 7, 31, "wc_pg", 0.0055, flat=True) + wear_, b=0.006, back=True)
    for s in (-1, 1):
        rb("DrawerSide", min(s * 0.63, s * 0.645), max(s * 0.63, s * 0.645), 0.19, 0.38, ZF - 0.02, 0.2, 0.0, "wc_lt")
    rb("DrawerFloor", -0.632, 0.632, 0.19, 0.2, ZF - 0.02, 0.2, 0.0, "wc_lt")
    for u in (-0.4, 0.4):       # bail pulls on cast plates
        pq = [(u + x, 0.293 + y) for (x, y) in [(-0.07, 0.0), (-0.05, -0.017), (-0.02, -0.014), (0.0, -0.028), (0.02, -0.014), (0.05, -0.017), (0.07, 0.0), (0.05, 0.017), (0.02, 0.014), (0.0, 0.028), (-0.02, 0.014), (-0.05, 0.017)]]
        drawn("PullPlate", pq, f, -0.001, 0.0065, "wc_br", b=0.002)
        for q in (-1, 1):
            tb("PullPost", f(u + q * 0.045, 0.295, 0.004), f(u + q * 0.045, 0.295, 0.02), 0.007, "wc_br", 8)
        sweep_tube("Pull", [f(u - 0.045, 0.295, 0.015), f(u - 0.046, 0.272, 0.02), f(u - 0.028, 0.258, 0.022), f(u, 0.254, 0.0225), f(u + 0.028, 0.258, 0.022), f(u + 0.046, 0.272, 0.02), f(u + 0.045, 0.295, 0.015)], 0.0048, "wc_br", 6)
    R = []       # the sleeve
    for i, (y, z, w) in enumerate(((0.36, 0.034, 0.05), (0.402, 0.02, 0.052), (0.4085, 0.0, 0.054), (0.401, -0.0165, 0.055), (0.34, -0.0185, 0.057), (0.27, -0.02, 0.061), (0.215, -0.019, 0.066), (0.2, -0.019, 0.068))):
        R.append([(0.05 + w * math.cos(a) + 0.012 * math.sin(y * 30), y, ZF - 0.038 + z + 0.0105 * math.sin(a) * (1 + 0.3 * math.cos(a * 3 + i))) for a in [2 * math.pi * k / 14 for k in range(14)]])
    bands("SleeveCaught", R, ["wc_g3"] * 5 + ["wc_lace", "wc_lace"])
    # --- the doors
    V0, V1, DW, HX, ZD = 0.437, 1.742, 0.668, 0.67, ZF - 0.0015

    def door(s, yaw, seed):
        with sub((s * HX, 0.0, ZD), yaw=yaw):
            pl = lambda u, v, w: (-s * u, v, -w)
            sh = grain(0.02, DW - 0.02, V0 + 0.01, V1 - 0.01, 17, seed, "wc_dk", 0.006, 0.12, 0.45) + [("wc_lt", blob(DW - 0.004, 1.06, 0.02, 0.09, seed)), ("wc_lt", blob(DW - 0.02, V0, 0.06, 0.016, seed + 1)), ("wc_lt", blob(0.1, V0, 0.04, 0.01, seed + 2))]
            o_ = wc_arch(0.1, DW - 0.1, V0 + 0.11, V1 - 0.07, 0.17) if s > 0 else wc_oval(DW / 2, 1.1, 0.215, 0.46)
            drawn("Door", rrect(0.0, DW, V0, V1, 0.004, 1), pl, 0.0, 0.024, "wc_w", holes=[o_], shapes=sh, b=0.005, back=True)
            if s > 0:       # a raised field in an arched molding
                wc_mold("ArchMold", wc_inset(o_, -0.02), pl, [(0.0, 0.022), (0.0, 0.031), (0.006, 0.0355), (0.013, 0.034), (0.019, 0.028), (0.024, 0.016), (0.034, 0.0115), (0.066, 0.024), (0.07, 0.0255)], "wc_w")
                fi = wc_inset(o_, 0.0495)
                drawn("ArchPanel", fi, pl, 0.02, 0.0272, "wc_p", shapes=grain(0.17, DW - 0.17, V0 + 0.18, V1 - 0.2, 9, 77, "wc_pg", 0.007, 0.2, 0.6), b=0.0017)
                drawn("ArchBack", wc_inset(o_, -0.03), pl, -0.0075, -0.0005, "wc_lt", b=0.0005, back=True)
                rc = (DW / 2, 1.14)
                for i in range(8):       # a carved rosette on it
                    a, L = 2 * math.pi * i / 8, []
                    for q in (0.0, 0.3, 0.65, 0.9, 1.0):
                        w = 0.021 * math.sin(math.pi * (0.12 + 0.86 * q)) + 0.001
                        (x, y) = (rc[0] + (0.014 + 0.062 * q) * math.cos(a), rc[1] + (0.014 + 0.062 * q) * math.sin(a))
                        L.append([pl(x - w * math.sin(a), y + w * math.cos(a), 0.0262), pl(x, y, 0.029 + 0.011 * math.sin(math.pi * (0.2 + 0.75 * q))), pl(x + w * math.sin(a), y - w * math.cos(a), 0.0262)])
                    loft_rings("Petalwork", L, "wc_w", sharp=80)
                ball3("RosetteKnob", pl(rc[0], rc[1], 0.03), 0.018, "wc_w", 10, rings=6)
            else:           # the mirror
                wc_mold("MirrorMold", wc_inset(o_, -0.018), pl, [(0.0, 0.022), (0.0, 0.032), (0.007, 0.038), (0.016, 0.037), (0.022, 0.03), (0.026, 0.029), (0.032, 0.016), (0.034, 0.008)], "wc_w")
                m_, cx_, cy_, gl = wc_inset(o_, 0.013), DW / 2 + 0.05, 1.0, []
                for (d, w) in ((-0.24, 0.07), (-0.11, 0.025), (0.2, 0.09)):       # slanting bands of light
                    gl.append(("wc_mir2", [(DW / 2 - 0.4, 0.65 + d), (DW / 2 + 0.4, 1.55 + d), (DW / 2 + 0.4, 1.55 + d + w), (DW / 2 - 0.4, 0.65 + d + w)]))
                for (a, ln) in ((20, 0.3), (75, 0.6), (140, 0.4), (205, 0.35), (262, 0.45), (318, 0.3)):       # cracks from one blow
                    a = math.radians(a)
                    t = Vector((math.cos(a), math.sin(a)))
                    nn = Vector((-t.y, t.x))
                    q = [Vector((cx_, cy_)) + t * ln * k + nn * 0.018 * math.sin(k * 7 + a * 3) * k for k in (0.03, 0.3, 0.6, 1.0)]
                    h = [0.003 * (1.15 - i / 3.2) for i in range(4)]
                    gl.append(("wc_crk", [tuple(p + nn * h[i]) for i, p in enumerate(q)] + [tuple(q[i] - nn * h[i]) for i in (3, 2, 1, 0)]))
                gl.append(("wc_crk", blob(cx_, cy_, 0.013, 0.013, 3, 7)))
                drawn("Mirror", m_, pl, 0.004, 0.0105, "wc_mir", shapes=gl, b=0.0005)
                drawn("MirrorBack", wc_inset(o_, -0.03), pl, -0.0075, -0.0005, "wc_lt", b=0.0005, back=True)
            for v in (0.56, 1.62):
                tb("Hinge", pl(-0.002, v - 0.035, 0.019), pl(-0.002, v + 0.035, 0.019), 0.008, "wc_br", 8)
                for q in (-1, 1):
                    tb("HingeTip", pl(-0.002, v + q * 0.034, 0.019), pl(-0.002, v + q * 0.047, 0.019), 0.0075, "wc_br", 8, r1=0.003)
            ku = DW - 0.04
            es = [(ku + x, 1.06 + y) for (x, y) in ((-0.012, -0.045), (0.0, -0.058), (0.012, -0.045), (0.017, -0.015), (0.013, 0.015), (0.018, 0.035), (0.0, 0.056), (-0.018, 0.035), (-0.013, 0.015), (-0.017, -0.015))]
            hole = [(ku + x, y) for (x, y) in ((-0.003, 1.03), (0.003, 1.03), (0.0025, 1.047), (0.006, 1.055), (0.0, 1.062), (-0.006, 1.055), (-0.0025, 1.047))]
            drawn("Escutcheon", es, pl, 0.022, 0.0306, "wc_br", shapes=[("wc_crk", hole)], b=0.002)
            if s > 0:       # the key
                tb("Key", pl(ku, 1.052, 0.028), pl(ku, 1.052, 0.062), 0.0038, "wc_br", 6)
                sweep_tube("KeyBow", [pl(ku + 0.011 * math.cos(a), 1.052 + 0.015 * math.sin(a), 0.066) for a in [2 * math.pi * i / 10 for i in range(10)]], 0.0032, "wc_br", 4, closed=True)
                tb("KeyBow", pl(ku - 0.011, 1.052, 0.064), pl(ku + 0.011, 1.052, 0.064), 0.0036, "wc_br", 6)
    door(1, 0, 41)
    door(-1, 12.5, 43)
    # --- shell and scrolls over the doors
    fz = F(ZF - 0.0005)
    drawn("Frieze", [(-0.66, 1.752), (0.66, 1.752), (0.66, 1.843), (-0.66, 1.843)], fz, -0.001, 0.0068, "wc_p", shapes=grain(1.76, 1.835, -0.64, 0.64, 4, 9, "wc_pg", 0.005, flat=True), b=0.002)
    ff = lambda u, v, w: fz(u, 1.766 + v * 0.9, 0.0065 + w)
    wc_shell(ff, 0.077, "wc_w")
    ball3("ShellKnob", ff(0, 0.0, 0.012), 0.016, "wc_w", 10, rings=6)
    for s in (-1, 1):
        wc_scroll(lambda u, v, w: ff(u, v + 0.033, w), s, "wc_w")
    # --- inside: the rail and what hangs on it
    tb("ClothesRail", (-0.704, 1.69, 0.03), (0.704, 1.69, 0.03), 0.011, "wc_br", 8)
    for (x, mk, h, w, yaw, seed, sl) in ((0.05, "wc_g2", 0.96, 0.165, 86, 3, 0.56), (-0.07, "wc_g1", 1.05, 0.16, 95, 5, 0.2), (-0.18, "wc_g4", 0.8, 0.162, 84, 8, 0.54), (-0.3, "wc_g3", 0.92, 0.165, 92, 11, 0.55)):
        garment((x, 1.605, 0.015), yaw, mk, h=h, w=w, d=0.04, seed=seed, sleeve=sl, flare=1.05, n=14, hook=False, folds=0.012)
        sweep_tube("Hook", [(x, 1.595, 0.03), (x, 1.66, 0.03), (x, 1.675, 0.04), (x, 1.695, 0.046), (x, 1.706, 0.034), (x, 1.703, 0.02)], 0.003, "wc_br", 4)
    # --- on top: the suitcase and the hat box
    with sub((-0.2, 1.9845, 0.02), yaw=-6):
        ring = lambda i, y: [(x, y, z) for (x, z) in dense_rrect(-0.35 + i, 0.35 - i, -0.205 + i, 0.205 - i, 0.04 - i * 0.6, 3, 3, 2)]
        bands("Suitcase", [ring(0.012, 0.0), ring(0.003, 0.004), ring(0.0, 0.014), ring(-0.002, 0.118), ring(0.003, 0.12), ring(0.003, 0.126), ring(-0.002, 0.128), ring(0.0, 0.2), ring(0.004, 0.209), ring(0.014, 0.213)], ["wc_case"] * 3 + ["wc_case2"] * 3 + ["wc_case"] * 3, sharp=40)
        for x in (-0.2, 0.2):      # two straps and their buckles
            sec = [(0.2125, 0.0), (0.214, 0.01), (0.214, 0.205), (0.2, 0.2198), (-0.2, 0.2198), (-0.214, 0.205), (-0.214, 0.01), (-0.2125, 0.0)]
            noback(loft_rings("Strap", [[(x + q, y, z) for (z, y) in sec] for q in (-0.018, 0.018)], "wc_case2", sharp=30), (0, -1, 0))
            frame_ring("Buckle", rrect(-x - 0.026, -x + 0.026, 0.05, 0.095, 0.005, 2), F(-0.213), -0.002, 0.0085, 0.007, "wc_br", grip=0.0)
        for x in (-0.07, 0.07):
            rb("HandleLug", x - 0.014, x + 0.014, 0.15, 0.172, -0.216, -0.2, 0.0, "wc_br")
        sweep_tube("SuitHandle", [(-0.07, 0.16, -0.21), (-0.066, 0.152, -0.228), (-0.04, 0.143, -0.237), (0.0, 0.14, -0.239), (0.04, 0.143, -0.237), (0.066, 0.152, -0.228), (0.07, 0.16, -0.21)], 0.0095, "wc_case2", 7)
        for (sx, sz) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):      # brass corners
            ball3("SuitCorner", (sx * 0.333, 0.1985, sz * 0.188), 0.0235, "wc_br", 8, 0.8, rings=5)
        sf = F(-0.2065)
        drawn("Sticker", wc_oval(-0.275, 0.07, 0.05, 0.034, 18), sf, -0.001, 0.0066, "wc_st1", shapes=[("wc_lace", [(-0.33, 0.058), (-0.22, 0.058), (-0.22, 0.082), (-0.33, 0.082)])], b=0.0005)
        text_mesh("StickerText", "RENO", 0.02, lambda u, v, w: sf(u - 0.275, v + 0.07, 0.0062 + w), 0.0066, "wc_crk", bold=0.015, res=1)
        drawn("Sticker", [(0.25, 0.04), (0.325, 0.05), (0.318, 0.1), (0.243, 0.09)], sf, -0.001, 0.0066, "wc_st2", shapes=[("wc_g1", [(0.262, 0.046), (0.315, 0.053), (0.287, 0.088)])], b=0.0005)
    hb = (0.42, 1.9845, 0.06)
    prof = [(0.0, 0.0), (0.0, 0.133), (0.004, 0.137), (0.105, 0.137), (0.105, 0.145), (0.108, 0.147), (0.146, 0.147), (0.151, 0.143), (0.153, 0.13), (0.153, 0.0)]
    o = revolve("HatBox", prof, hb, "y", "wc_hat", 28, sharp=40)
    o.data.materials.append(mat("wc_hat2"))
    for q in o.data.polygons:       # striped sides, a plain lid
        p = b2g(q.center)
        if 1.995 < p.y < 2.088 and math.hypot(p.x - hb[0], p.z - hb[2]) > 0.12 and int(math.atan2(p.z - hb[2], p.x - hb[0]) / (2 * math.pi) * 28 + 28.5) % 2:
            q.material_index = 1
    sweep_tube("HatCord", [(hb[0] - 0.1, hb[1] + 0.15, hb[2] - 0.02), (hb[0] - 0.05, hb[1] + 0.165, hb[2] - 0.01), (hb[0], hb[1] + 0.157, hb[2]), (hb[0] + 0.05, hb[1] + 0.165, hb[2] + 0.015), (hb[0] + 0.1, hb[1] + 0.15, hb[2] + 0.02)], 0.005, "wc_hat2", 5)
    colbox(0, -0.8, 0.8, 0.0, 2.0, -0.3, 0.3)
