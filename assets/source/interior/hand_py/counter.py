# counter: the gas station's till. Deep green panelling with cream fields, one kicked in; a glass case of
# snacks nobody else would sell, its pane smashed; a brass foot rail off its bracket at one end; on the
# worn plank top a round-shouldered register with its drawer out, a bell, a gum jar, maps. The clerk's
# side (+z) has drawers, one gone, and shelves with the things a clerk needs.
# 2.0 x 1.0 x 0.8 m, customers at -z.
COLORS.update(roles({"cn_p": "green_deep", "cn_f": "wall_cream", "cn_w": "wood", "cn_w2": "wood_dk", "cn_w3": "cardboard", "cn_in": "stone", "cn_ch": "steel_lt", "cn_st": "steel", "cn_dk": "gunmetal", "cn_k": "black", "cn_br": "brass",
                     "cn_pa": "paper", "cn_red": "red", "cn_rd": "red_dk", "cn_reg": "maroon", "cn_or": "orange", "cn_ye": "amber", "cn_nv": "navy", "cn_pk": "pink", "cn_te": "teal", "cn_pu": "purple", "cn_gr": "green", "cn_cu": "copper",
                     "cn_sky": "sky", "cn_dn": "denim", "cn_ca": "caramel", "cn_mo": "moss"}))

CF = lambda z0: (lambda u, v, w: (-u, v, z0 - w))             # flat things facing the customer: u to the reader's right
CB = lambda z0: (lambda u, v, w: (u, v, z0 + w))              # ... and facing the clerk


def cn_text(s, size, x, y, z, mk, side=-1, bold=0.015, res=1, name="CounterText"):
    """Lettering on an upright face at z: side -1 faces the customer, 1 the clerk."""
    return text_mesh(name, s, size, lambda u, v, w: (x + side * u, y + v, z + side * w), 0.0062, mk, bold, res=res)


def cn_spots(o, mk, keys, S, seed=1, L=0.03, rough=0.45, reach=0.03, dens=0.2):
    """A few worn places, each a wandering blob (center, radius), and no more."""
    densify(o, dens)
    f = lambda p, n=None: max(r * (1 + rough * (N3(p, 0.6 / r, seed) + 0.6 * N3(p, 1.7 / r, seed + 3))) - (p - Vector(c)).length for (c, r) in S)
    fine(o, f, L, reach)
    paint_rules(o, [(mk, f, list(keys))])
    return o


def cn_band(o, mk, pick):
    """Paints the faces whose middle pick(x, y, z) takes, in the frame the piece was built in."""
    R_, o_ = _XF[0] or (_rot(), Vector((0.0, 0.0, 0.0)))
    o.data.materials.append(mat(mk))
    k, inv = len(o.data.materials) - 1, R_.transposed()
    for f in o.data.polygons:
        if pick(*(inv @ (b2g(f.center) - o_))):
            f.material_index = k
    return o


def cn_flat(o, s=-1):
    """Keeps only the faces of lettering that look at the reader: for names behind glass."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    R_ = _XF[0][0] if _XF[0] else _rot()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if (R_.transposed() @ b2g(f.normal)).z * s < 0.7], context="FACES")
    bm.to_mesh(o.data)
    bm.free()


def cn_block(base, x0, x1, y0, y1, z0, z1, mk, e=0.0035):
    """A block on an upright face, its front edges (z0) eased."""
    q = lambda i: [(x0 + i, y0 + i), (x1 - i, y0 + i), (x1 - i, y1 - i), (x0 + i, y1 - i)]
    return loft_rings(base, [[(x, y, z) for (x, y) in q(i)] for (z, i) in ((z1, 0.0), (z0 + e, 0.0), (z0, e))], mk, sharp=20)


def cn_liner(poly, z0, z1, mk, sharp=25):
    """The inside of an opening: poly (x, y) from z0 to its back wall at z1, seen from within."""
    o = obj_from("Liner", skin([[(x, y, z) for (x, y) in poly] for z in (z0, (z0 + z1) / 2, z1)], closed=True, cap1=True), [mk], sharp=sharp)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    back = [f for f in bm.faces if abs(b2g(f.calc_center_median()).z - z1) < 1e-4]
    if sum(b2g(f.normal).z * f.calc_area() for f in back) * (z0 - z1) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bm.to_mesh(o.data)
    bm.free()
    densify(o, 0.4)
    return o


def cn_cull(levels):
    """Drops the undersides that rest on something: nobody can see them."""
    for o in [o for o in S["coll"].objects if o.type == "MESH"]:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.normal_update()
        gone = [f for f in bm.faces if b2g(f.normal).y < -0.95 and any(-0.0035 < b2g(f.calc_center_median()).y - y < 0.0012 for y in levels)]
        bmesh.ops.delete(bm, geom=gone, context="FACES")
        bm.to_mesh(o.data)
        bm.free()


def cn_bell(x, y, z, k=1.0, tilt=0.0):
    with sub((x, y, z), roll=tilt):
        revolve("BellFoot", [(0, 0), (0, 0.044 * k), (0.005 * k, 0.047 * k), (0.011 * k, 0.045 * k), (0.015 * k, 0.034 * k), (0.015 * k, 0)], (0, 0, 0), "y", "cn_dk", 28)
        revolve("Bell", [(0.0145 * k, 0), (0.0145 * k, 0.039 * k), (0.018 * k, 0.0405 * k), (0.024 * k, 0.039 * k), (0.036 * k, 0.033 * k), (0.046 * k, 0.0225 * k), (0.051 * k, 0.01 * k), (0.052 * k, 0)], (0, 0, 0), "y", "cn_br", 28, sharp=50)
        revolve("BellPin", [(0.05 * k, 0), (0.05 * k, 0.0045 * k), (0.06 * k, 0.0045 * k), (0.061 * k, 0.0095 * k), (0.066 * k, 0.0085 * k), (0.068 * k, 0)], (0, 0, 0), "y", "cn_br", 12)


def cn_box(x, y, z, w, h, d, mk, band, words, ink, size, yaw=0.0, pitch=0.0, roll=0.0):
    """A carton with its name on a band across the front (w, d: half sizes)."""
    with sub((x, y, z), yaw=yaw, pitch=pitch, roll=roll):
        rb("SnackBox", -w, w, 0, h, -d, d, 0.0, mk)
        slab("SnackBand", rrect(-w + 0.008, w - 0.008, h * 0.22, h * 0.8, 0.008, 2), CF(-d), -0.002, 0.0062, band)
        n = len(words)
        for i, t in enumerate(words):
            cn_flat(cn_text(t, size, 0, h * 0.51 + (n - 1 - 2 * i) * size * 0.68, -d - 0.0062, ink, name="SnackName"))


def cn_bag(x, y, z, w, h, t, mk, lab, words, ink, size, yaw=0.0, pitch=0.0, roll=0.0):
    """A puffed bag, crimped shut at both ends (w, t: half sizes)."""
    pw = lambda c: math.copysign(abs(c) ** 0.75, c)
    with sub((x, y, z), yaw=yaw, pitch=pitch, roll=roll):
        rr = []
        for (v, a, b) in ((0.0, 0.96, 0.1), (0.07, 0.97, 0.1), (0.15, 0.94, 0.55), (0.32, 0.93, 0.95), (0.5, 0.94, 1.0), (0.68, 0.93, 0.95), (0.85, 0.94, 0.55), (0.93, 0.98, 0.1), (1.0, 0.97, 0.1)):
            rr.append([(w * a * pw(math.cos(q)), h * v, t * b * pw(math.sin(q))) for q in [2 * math.pi * (i + 0.5) / 14 for i in range(14)]])
        loft_rings("SnackBag", rr, mk, sharp=75)
        slab("SnackLabel", [(w * 0.68 * math.cos(q), h * 0.5 + h * 0.2 * math.sin(q)) for q in [2 * math.pi * i / 16 for i in range(16)]], CF(-t), -0.012, 0.003, lab)
        n = len(words)
        for i, s_ in enumerate(words):
            cn_flat(cn_text(s_, size, 0, h * 0.5 + (n - 1 - 2 * i) * size * 0.66, -t - 0.003, ink, name="SnackName"))


def cn_drawer(x0, x1, y0, y1, z, mk, pull="cn_br", out=0.0, yaw=0.0):
    """A drawer front on the clerk's side, with a cup pull."""
    with sub(((x0 + x1) / 2, (y0 + y1) / 2, z + out), yaw=yaw):
        a, b = (x1 - x0) / 2, (y1 - y0) / 2
        o = loft_rings("DrawerFace", [[(x, y, w) for (x, y) in rrect(-a + i, a - i, -b + i, b - i, max(0.003, 0.008 - i * 0.2), 2)] for (w, i) in ((-0.004 - out, 0.0), (0.011, 0.0), (0.0155, 0.0045), (0.0155, 0.018), (0.0215, 0.0235))], mk, sharp=20)
        noback(o, (0, 0, -1))
        densify(o, 0.22)
        rr = []                                               # the cup pull: half a bowl, open below
        for k in range(9):
            q = math.pi * k / 8
            rr.append([(-0.046 * math.cos(q) * s, 0.004 + 0.027 * math.sin(q) * s, 0.0205 + dz) for (s, dz) in ((1.12, 0.0), (1.12, 0.0035), (1.0, 0.008), (0.82, 0.0185), (0.55, 0.0215), (0.0, 0.0225))])
        o = obj_from("CupPull", skin(rr, closed=False), [pull], sharp=60)
        thicken(o, 0.002)


def counter():
    at()
    T, ZF, ZB = 0.94, -0.335, 0.33                            # the top, the carcass's front and back
    X = 0.955
    P, FLD = "cn_p", "cn_f"
    # --- the carcass: a sleeve, a front and a back plate with their openings, a lining behind each ------------------
    ring = lambda z: [(x, y, z) for (x, y) in rrect(-X, X, 0.02, 0.897, 0.004, 1)]
    o = noback(obj_from("Cabinet", skin([ring(ZF), ring(0.0), ring(ZB)], closed=True), [P], sharp=15), (0, 1, 0))
    noback(o, (0, -1, 0))
    cn_spots(o, "cn_w", [P], [((X, 0.2, -0.3), 0.055), ((-X, 0.52, -0.33), 0.045), ((-X, 0.16, 0.27), 0.04)], 4, L=0.03)
    case = rrect(-0.885, -0.075, 0.215, 0.82, 0.016, 3)       # customer's left
    kick = rrect(0.535, 0.875, 0.235, 0.79, 0.004, 1)
    noback(plate("FacePlate", rrect(-X + 0.007, X - 0.007, 0.03, 0.893, 0.004, 1), [case[::-1], kick[::-1]], CF(ZF), -0.004, 0.0065, P, sharp=15))
    cn_liner([(-u, v) for (u, v) in case], ZF + 0.0042, -0.07, "cn_in")
    cn_liner([(-u, v) for (u, v) in kick], ZF + 0.0042, -0.12, "cn_k")
    bay, gone = rrect(-0.9, 0.12, 0.15, 0.84, 0.006, 1), rrect(0.2, 0.895, 0.4, 0.6, 0.006, 1)
    o = plate("BackPlate", rrect(-X + 0.007, X - 0.007, 0.1, 0.893, 0.004, 1), [bay[::-1], gone[::-1]], CB(ZB), -0.004, 0.0065, P, sharp=15)
    noback(o, (0, 0, -1))
    cn_spots(o, "cn_w", [P], [((0.16, 0.8, ZB + 0.0065), 0.035), ((-0.93, 0.6, ZB + 0.0065), 0.03)], 8)
    cn_liner(bay, ZB - 0.0042, -0.045, "cn_w3")
    cn_liner(gone, ZB - 0.0042, 0.02, "cn_w2")
    bx("Toe", (0, 0.05, 0.2), (X - 0.02, 0.05, 0.1), "cn_dk")
    ZP = ZF - 0.0065
    # skirting round the front and the ends, with a rounded lip
    r_ = 0.018
    arc = lambda cx, cz, a0: [(cx + r_ * math.cos(math.radians(a0 + 22.5 * i)), cz + r_ * math.sin(math.radians(a0 + 22.5 * i))) for i in range(5)]
    U = [(-X - 0.001, ZB)] + arc(-X + r_ - 0.001, ZP + r_, 180) + arc(X - r_ + 0.001, ZP + r_, 270) + [(X + 0.001, ZB)]
    o = wrap_bar("Skirting", U, [(-0.004, 0.0), (0.018, 0.0), (0.018, 0.085), (0.0155, 0.094), (0.0085, 0.1), (0.0065, 0.112), (-0.004, 0.115)], P, sharp=35)
    cn_spots(o, "cn_w", [P], [((-0.35, 0.02, ZP - 0.018), 0.06), ((0.7, 0.09, ZP - 0.018), 0.04), ((-X, 0.05, -0.34), 0.05)], 13, L=0.03, dens=0.5)
    wrap_bar("Cornice", U, [(-0.004, 0.853), (0.0065, 0.856), (0.009, 0.865), (0.018, 0.874), (0.0195, 0.8965), (-0.004, 0.8965)], P, sharp=35)
    # reeded posts at the corners and between case and panels
    for x in (-0.9345, 0.0, 0.9345):
        cn_block("PostFoot", x - 0.027, x + 0.027, 0.112, 0.175, ZP - 0.0165, ZP + 0.003, P)
        cn_block("PostHead", x - 0.027, x + 0.027, 0.81, 0.858, ZP - 0.0165, ZP + 0.003, P)
        if x:
            rb("PostBack", x - 0.027, x + 0.027, 0.17, 0.815, ZP - 0.0065, ZP + 0.02, 0.0, P)
        for q in (-1, 0, 1):
            noback(tb("Reed", (x + q * 0.0155, 0.17, ZP - 0.0035), (x + q * 0.0155, 0.815, ZP - 0.0035), 0.0105, FLD if q == 0 else P, 12))
    # --- the two panels; somebody's boot went through the second ------------------------------------------------------
    MOLD = ((0.0, 0.0), (0.011, 0.002), (0.0145, 0.009), (0.0125, 0.02), (0.0065, 0.026), (-0.002, 0.034))
    for (u0, u1) in ((0.05, 0.445), (0.48, 0.895)):
        loft_rings("PanelMold", [[(-u, v, ZP - w) for (u, v) in rrect(u0 + i, u1 - i, 0.195 + i, 0.83 - i, 0.004, 1)] for (w, i) in MOLD], P, cap=False, sharp=40)
    u0, u1 = 0.05, 0.445
    o = loft_rings("PanelField", [[(-u, v, ZP - w) for (u, v) in rrect(u0 + i, u1 - i, 0.195 + i, 0.83 - i, 0.004, 1)] for (w, i) in ((-0.001, 0.028), (0.0065, 0.033), (0.0065, 0.052), (0.0125, 0.066))], FLD, sharp=14)
    noback(o)
    cn_spots(o, "cn_w3", [FLD], [((-0.12, 0.27, ZP - 0.0125), 0.035), ((-0.4, 0.72, ZP - 0.0125), 0.022)], 5)
    rag = [(0.6, 0.3), (0.655, 0.345), (0.69, 0.285), (0.74, 0.33), (0.78, 0.3), (0.79, 0.375), (0.835, 0.4), (0.8, 0.45), (0.825, 0.53), (0.765, 0.515), (0.745, 0.585), (0.7, 0.53), (0.655, 0.56), (0.645, 0.48), (0.585, 0.47), (0.615, 0.4), (0.58, 0.36)]
    plate("BrokenField", rrect(0.508, 0.867, 0.223, 0.802, 0.004, 1), [rag[::-1]], CF(ZP), -0.004, 0.0065, FLD, sharp=30)
    densify(S["coll"].objects[-1], 0.22)
    for (a, b, c, bend) in (((0.655, 0.345), (0.69, 0.285), (0.69, 0.4), 0.03), ((0.645, 0.48), (0.585, 0.47), (0.68, 0.44), 0.04), ((0.765, 0.515), (0.745, 0.585), (0.735, 0.47), 0.035), ((0.835, 0.4), (0.8, 0.45), (0.755, 0.41), 0.03)):
        loft_rings("Splinter", [[(-q[0], q[1], ZP + w + (bend if k == 2 else 0.0)) for k, q in enumerate((a, b, c))] for w in (-0.003, 0.0035)], "cn_w3", sharp=30)     # bent inwards

    # --- the ends: one framed panel each ------------------------------------------------------------------------------
    for s in (-1, 1):
        for (mk, st, sh) in ((P, MOLD, 40), (FLD, ((-0.001, 0.028), (0.0065, 0.033), (0.0065, 0.052), (0.0125, 0.066)), 14)):
            o = loft_rings("EndPanel", [[(s * (X + w), v, s * u) for (u, v) in rrect(-0.28 + i, 0.28 - i, 0.195 + i, 0.83 - i, 0.004, 1)] for (w, i) in st], mk, cap=mk != P, sharp=sh)
            densify(o, 0.22)
            noback(o, (-s, 0, 0))

    # --- the glass case: a nickel frame, two shelves, a smashed pane ----------------------------------------------------
    loft_rings("CaseFrame", [[(-u, v, ZP - w) for (u, v) in rrect(-0.885 + i, -0.075 - i, 0.215 + i, 0.82 - i, max(0.004, 0.016 - i), 3)] for (w, i) in ((-0.001, -0.026), (0.012, -0.026), (0.017, -0.02), (0.017, -0.004), (0.012, 0.0065), (-0.012, 0.0065))], "cn_ch", cap=False, sharp=40)
    for (x, y) in ((0.098, 0.2), (0.48, 0.2), (0.862, 0.2), (0.098, 0.8345), (0.48, 0.8345), (0.862, 0.8345)):
        tb("CaseScrew", (x, y, ZP - 0.015), (x, y, ZP - 0.0195), 0.0055, "cn_dk", 8)
    hole = [(-0.46, 0.39), (-0.36, 0.43), (-0.33, 0.33), (-0.27, 0.41), (-0.15, 0.36), (-0.2, 0.48), (-0.11, 0.55), (-0.21, 0.57), (-0.17, 0.69), (-0.27, 0.63), (-0.33, 0.74), (-0.37, 0.62), (-0.5, 0.66), (-0.43, 0.54), (-0.53, 0.47), (-0.42, 0.47)]
    plate("CaseGlass", rrect(-0.884, -0.076, 0.216, 0.819, 0.016, 3), [hole[::-1]], CF(ZF), -0.002, 0.003, "city_glass", sharp=30)
    Y1, Y2 = 0.4215, 0.6215
    for y in (Y1, Y2):
        rb("CaseShelf", 0.0765, 0.8835, y - 0.0095, y, -0.262, -0.072, 0.0, "cn_ch")
        noback(rb("PriceRail", 0.0775, 0.8825, y - 0.016, y + 0.0075, -0.2695, -0.261, 0.0, "cn_w2"))
        for x in (0.16, 0.36, 0.6, 0.79):
            noback(rb("PriceTag", x - 0.022, x + 0.022, y - 0.0135, y + 0.0055, -0.2755, -0.268, 0.0, "cn_pa" if x != 0.36 else "cn_ye"))
    Y0 = 0.2155
    # top shelf
    cn_box(0.8, Y2, -0.2, 0.062, 0.135, 0.022, "cn_rd", "cn_pa", ("SORRY", "BARS"), "cn_rd", 0.021, yaw=4)
    cn_box(0.655, Y2, -0.195, 0.062, 0.135, 0.022, "cn_rd", "cn_pa", ("SORRY", "BARS"), "cn_rd", 0.021, yaw=-5)
    cn_bag(0.495, Y2, -0.185, 0.068, 0.165, 0.03, "cn_or", "cn_pa", ("DUST", "PUFFS"), "cn_nv", 0.019, yaw=3, pitch=-4)
    cn_bag(0.24, Y2, -0.185, 0.068, 0.165, 0.03, "cn_or", "cn_pa", ("DUST", "PUFFS"), "cn_nv", 0.019, yaw=-6, pitch=-4, roll=-13)
    # middle shelf: a jar of eggs, nails, mints
    revolve("EggJar", [(0.0, 0.0), (0.0, 0.056), (0.008, 0.062), (0.105, 0.062), (0.125, 0.05), (0.125, 0.0)], (0.795, Y1 + 0.001, -0.185), "y", "city_glass", 22)
    for k, (dx, dy, dz) in enumerate(((-0.026, 0.026, -0.02), (0.028, 0.026, -0.012), (0.0, 0.026, 0.028), (-0.02, 0.068, 0.0), (0.024, 0.07, -0.016), (0.01, 0.072, 0.028))):
        with sub((0.795 + dx, Y1 + dy, -0.185 + dz), roll=40 * k, pitch=25 * k):
            revolve("Egg", [(-0.023, 0.0), (-0.016, 0.0145), (0.0, 0.0205), (0.013, 0.0165), (0.026, 0.0)], (0, 0, 0), "y", "cn_f" if k != 3 else "cn_mo", 10, sharp=80)
    revolve("EggLid", [(0.123, 0.0), (0.123, 0.054), (0.142, 0.054), (0.146, 0.05), (0.146, 0.0)], (0.795, Y1, -0.185), "y", "cn_rd", 20)
    cn_bag(0.63, Y1, -0.185, 0.064, 0.155, 0.028, "cn_k", "cn_ye", ("HOT", "NAILS"), "cn_k", 0.02, yaw=-4, pitch=-4)
    cn_box(0.335, Y1, -0.2, 0.06, 0.1, 0.025, "cn_te", "cn_pa", ("MOSS", "MINTS"), "cn_p", 0.019, yaw=9)
    cn_box(0.33, Y1 + 0.1, -0.19, 0.06, 0.045, 0.025, "cn_te", "cn_pa", ("MOSS",), "cn_p", 0.015, yaw=-8)
    # case floor
    for k in range(3):
        cx, cz = 0.82 - 0.0955 * k, -0.19 + 0.01 * (k % 2)
        o = revolve("StewCan", [(0, 0), (0, 0.043), (0.008, 0.0415), (0.1, 0.0415), (0.108, 0.043), (0.102, 0.037), (0.102, 0)], (cx, Y0, cz), "y", "cn_ch", 20)
        cn_band(o, ("cn_nv", "cn_nv", "cn_rd")[k], lambda x, y, z: Y0 + 0.01 < y < Y0 + 0.098)
        text_mesh("CanName", ("STEW", "STEW", "STEW?")[k], 0.02, lambda u, v, w, cx=cx, cz=cz: (cx - (0.0412 + w) * math.sin(u / 0.0415), Y0 + 0.055 + v, cz - (0.0412 + w) * math.cos(u / 0.0415)), 0.0062, "cn_pa", 0.015, res=1)
        cn_flat(S["coll"].objects[-1])
    cn_box(0.475, Y0, -0.185, 0.066, 0.15, 0.024, "cn_pu", "cn_ye", ("BEEF", "MAYBE"), "cn_pu", 0.021, yaw=5)
    with sub((0.2, Y0 + 0.029, -0.19), yaw=-25, pitch=90):    # a bag on its back, dropped by somebody in a hurry
        cn_bag(0, -0.08, 0, 0.064, 0.155, 0.028, "cn_pk", "cn_pa", ("FLUFF",), "cn_rd", 0.022)
    rnd = random.Random(7)
    for k in range(7):                                         # the pane, or what is left of it
        x, z = 0.13 + 0.06 * k + rnd.uniform(-0.02, 0.02), -0.3 + rnd.uniform(0.0, 0.035)
        with sub((x, Y0 + 0.001, z), yaw=rnd.uniform(0, 360)):
            q = rnd.uniform(0.012, 0.024)
            slab("GlassShard", [(-q, -q * 0.5), (q * 1.2, -q * 0.3), (-q * 0.2, q)], lambda u, v, w: (u, w, v), 0.0, 0.004, "cn_sky")

    # --- the foot rail: brass, on three brackets once ------------------------------------------------------------------
    R_ = [(0.93, 0.165, -0.372), (0.3, 0.165, -0.372), (-0.25, 0.165, -0.372), (-0.55, 0.142, -0.3735), (-0.8, 0.098, -0.38), (-0.945, 0.066, -0.3835)]
    sweep_tube("FootRail", smooth_path(R_, 3), 0.0155, "cn_br", 14)
    for (p, d) in ((R_[0], 1), (R_[-1], -1)):
        with sub(p, roll=0 if d > 0 else 12):
            revolve("RailCap", [(-0.012, 0.0), (-0.012, 0.0185), (0.004, 0.02), (0.013, 0.015), (0.0165, 0.0)] if d > 0 else [(-0.0165, 0.0), (-0.013, 0.015), (-0.004, 0.02), (0.012, 0.0185), (0.012, 0.0)], (0, 0, 0), "x", "cn_br", 16)
    for x in (0.86, 0.0, -0.86):
        zr = ZP - 0.0165 if x == 0.0 else ZP
        revolve("RailRose", [(0.004, 0.0), (0.004, 0.026), (-0.003, 0.026), (-0.0065, 0.018), (-0.0065, 0.0)], (x, 0.146, zr), "z", "cn_br", 18)
        if x > -0.5:
            sweep_tube("RailArm", [(x, 0.146, ZP - 0.004), (x, 0.142, -0.362), (x, 0.146, -0.372), (x, 0.158, -0.372)], 0.0085, "cn_br", 10)
    tb("ArmStub", (-0.86, 0.146, ZP - 0.004), (-0.858, 0.149, ZP - 0.017), 0.0085, "cn_br", 10, r1=0.006)

    # --- the top: three thick planks with a rounded nose, worn pale where the money slid -------------------------------
    nose = lambda z, s: [(z + s * 0.006, 0.8965), (z + s * 0.0015, 0.9), (z, 0.907), (z, 0.922), (z + s * 0.003, 0.932), (z + s * 0.009, 0.938), (z + s * 0.018, T)]
    worn = (((-0.2, T, -0.415), 0.055), ((-0.1, T, -0.415), 0.07), ((0.02, T, -0.415), 0.06), ((0.11, T, -0.415), 0.04)), (), ()
    for k, (a, b) in enumerate(((-0.4, -0.137), (-0.135, 0.133), (0.135, 0.4))):
        A = nose(a, 1) if k == 0 else [(a, 0.8965), (a, T - 0.003), (a + 0.003, T)]
        B = nose(b, -1)[::-1] if k == 2 else [(b - 0.003, T), (b, T - 0.003), (b, 0.8965)]
        ends = [(-0.998, 0.007), (-0.992, 0.0015), (-0.982, 0.0), (0.982, 0.0), (0.992, 0.0015), (0.998, 0.007)]
        o = loft_rings("Plank", [[(x, min(y, T - d), z) for (z, y) in A + B] for (x, d) in ends], "cn_w", sharp=30)
        if worn[k]:
            cn_spots(o, "cn_w3", ["cn_w"], worn[k], 20 + k, L=0.04, rough=0.25, dens=0.7)
    bx("PlankGap", (0, 0.9165, 0), (0.97, 0.0125, 0.3), "cn_k")

    cn_register(-0.45, T, -0.01)
    # --- along the customer's edge --------------------------------------------------------------------------------------
    cn_bell(-0.08, T - 0.0005, -0.285)
    with sub((0.135, T, -0.19), yaw=-7):                       # the house policy
        lean = math.radians(14)
        for s in (-1, 1):
            fs = lambda u, v, w, s=s: (s * u, v * math.cos(lean) + w * math.sin(lean), s * (0.037 - v * math.sin(lean) + w * math.cos(lean)))
            slab("PolicyCard", rrect(-0.105, 0.105, 0.0, 0.153, 0.004, 1), fs, -0.0035, 0.0, "cn_pa")
            for (t_, sz, v, mk) in ((("NO REFUNDS.", 0.023, 0.112, "cn_red"), ("NO FUEL.", 0.034, 0.063, "cn_nv")) if s < 0 else (("NO NAPPING", 0.022, 0.095, "cn_nv"), ("(AGAIN)", 0.019, 0.058, "cn_red"))):
                text_mesh("PolicyText", t_, sz, lambda u, v_, w, v=v, fs=fs: fs(u, v + v_, w), 0.0062, mk, 0.015, res=2 if s < 0 else 1)
    # gum, by the jar
    gx, gz, gr = 0.385, -0.235, 0.074
    revolve("GumJar", [(0.0, 0.0), (0.0, gr - 0.008), (0.008, gr), (0.115, gr), (0.14, gr - 0.016), (0.15, gr - 0.018), (0.15, 0.0)], (gx, T + 0.001, gz), "y", "city_glass", 28, sharp=60)
    rnd = random.Random(3)
    for row, (n, q, yy) in enumerate(((9, 0.052, 0.0175), (8, 0.052, 0.045), (7, 0.049, 0.072), (3, 0.02, 0.09))):
        for k in range(n):
            a = 2 * math.pi * (k + 0.37 * row) / n
            ball3("Gum", (gx + q * math.cos(a), T + yy + rnd.uniform(-0.002, 0.002), gz + q * math.sin(a)), 0.0155, ("cn_red", "cn_ye", "cn_sky", "cn_pk", "cn_pa", "cn_or", "cn_gr")[(k * 3 + row * 2) % 7], 8, rings=4)
    with sub((gx + 0.003, T + 0.149, gz), roll=5, pitch=-4):
        revolve("GumLid", [(-0.004, 0.0), (-0.004, 0.0625), (0.0, 0.0645), (0.016, 0.0645), (0.021, 0.06), (0.024, 0.04), (0.024, 0.0)], (0, 0, 0), "y", "cn_rd", 28)
        revolve("GumKnob", [(0.022, 0.0), (0.022, 0.008), (0.028, 0.008), (0.036, 0.014), (0.043, 0.0095), (0.045, 0.0)], (0, 0, 0), "y", "cn_br", 14)
    cy = lambda u, v, w: (gx - (gr + w) * math.sin(u / gr + 0.12), T + 0.063 + v, gz - (gr + w) * math.cos(u / gr + 0.12))
    lay(slab("GumLabel", rrect(-0.052, 0.052, -0.034, 0.034, 0.01, 3), lambda u, v, w: (u, v, w), -0.002, 0.003, "cn_pa"), cy, 0.022)
    for (t_, sz, v, mk) in (("GUM", 0.026, 0.0095, "cn_red"), ("MOSTLY NEW", 0.0115, -0.019, "cn_nv")):
        text_mesh("GumText", t_, sz, lambda u, v_, w, v=v: cy(u, v + v_, w + 0.0028), 0.0062, mk, 0.015, res=2)

    cn_maps(0.7, T, 0.02)
    with sub((0.715, T, -0.245), yaw=-9):                      # one of them, never folded back
        rr, way = [], lambda x: 0.03 * math.sin(x * 19) + 0.015
        for i in range(17):
            x, h = -0.165 + 0.33 * i / 16, 0.0075 + 0.02 * (1 - abs(i % 4 - 2) / 2)
            q = way(x)
            rr.append([(x, h, -0.085), (x, h, q - 0.0042), (x, h, q + 0.0042), (x, h, 0.085), (x, h - 0.0065, 0.085), (x, h - 0.0065, -0.085)])
        o = loft_rings("OpenMap", rr, "cn_pa", sharp=20)
        cn_band(o, "cn_red", lambda x, y, z: abs(z - way(x)) < 0.002 and y > 0.0075)
        R0, o0 = _XF[0]
        loc = lambda p: R0.transposed() @ (p - o0)
        lake = lambda p, n=None: 0.026 - math.hypot((loc(p).x - 0.09) * 0.75, loc(p).z + 0.048) + 0.008 * N3(p, 40, 2) if n is None or n.y > 0.3 else -1.0
        fine(o, lake, 0.014, 0.01)
        paint_rules(o, [("cn_sky", lake, ["cn_pa"])])

    # --- the clerk's side: drawers on the right, one of them somewhere else ---------------------------------------------
    ZD = ZB + 0.0065
    cn_drawer(0.2, 0.895, 0.63, 0.84, ZD, FLD)
    cn_drawer(0.2, 0.895, 0.13, 0.37, ZD, FLD)
    for s in (0.222, 0.873):
        rb("Runner", s - 0.011, s + 0.011, 0.406, 0.428, 0.03, ZB - 0.008, 0.0, "cn_w")
    with sub((0.56, 0.4065, 0.22), yaw=12):                    # what fell behind it
        rb("SpareKey", -0.03, 0.02, 0.0, 0.007, -0.005, 0.005, 0.0, "cn_br")
        revolve("KeyBow", [(0.0, 0.0), (0.0, 0.015), (0.007, 0.015), (0.007, 0.0)], (0.03, 0, 0), "y", "cn_br", 14)
    cn_text("CASH", 0.03, 0.36, 0.79, ZD + 0.0215, "cn_p", 1, name="DrawerText")
    cn_text("MORE SNACKS", 0.026, 0.41, 0.318, ZD + 0.0215, "cn_p", 1, name="DrawerText")
    # the shelves under the till
    rb("BayShelf", -0.899, 0.119, 0.478, 0.496, -0.04, 0.3, 0.002, "cn_w")
    SH, FL = 0.496, 0.1505
    rnd = random.Random(5)
    with sub((-0.7, SH, 0.1), yaw=3):                          # paper bags, flat, with a brick on them
        y = 0.0
        for k in range(5):
            h = 0.012 + 0.003 * (k % 2)
            with sub((rnd.uniform(-0.008, 0.008), y, rnd.uniform(-0.008, 0.008)), yaw=rnd.uniform(-4, 4)):
                rb("PaperBags", -0.12, 0.12, 0.0, h, -0.08, 0.085, 0.0, "cn_w3" if k % 2 else "cn_ca")
            y += h
        rb("Brick", -0.055, 0.055, y, y + 0.055, -0.03, 0.035, 0.004, "cn_rd")
    for (x, y, z) in ((-0.42, SH, 0.2), (-0.31, SH, 0.18), (-0.2, SH, 0.21), (-0.36, SH + 0.1355, 0.19)):     # motor oil, more or less
        o = revolve("OilCan", [(0, 0), (0, 0.052), (0.006, 0.05), (0.129, 0.05), (0.135, 0.052), (0.129, 0.045), (0.129, 0)], (x, y, z), "y", "cn_ch", 18)
        cn_band(o, "cn_ye", lambda px, py, pz, y=y: y + 0.005 < py < y + 0.13)
        text_mesh("OilText", "OIL-ISH", 0.0205, lambda u, v, w, x=x, y=y, z=z: (x + (0.0497 + w) * math.sin(u / 0.05), y + 0.07 + v, z + (0.0497 + w) * math.cos(u / 0.05)), 0.0062, "cn_k", 0.02, res=1)
    with sub((0.015, SH, 0.16), yaw=-14):                      # a lunch box
        rb("LunchBox", -0.085, 0.085, 0.0, 0.085, -0.055, 0.055, 0.008, "cn_dn")
        loft_rings("LunchLid", [[(x, 0.084 + 0.05 * math.sin(a) * k, 0.055 * math.cos(a) * k) for a in [math.pi * i / 10 for i in range(11)]] for (x, k) in ((-0.085, 0.94), (-0.08, 1.0), (0.08, 1.0), (0.085, 0.94))], "cn_dn", sharp=40)
        for x in (-0.05, 0.05):
            rb("LunchLatch", x - 0.009, x + 0.009, 0.066, 0.1, 0.052, 0.0625, 0.0, "cn_ch")
        sweep_tube("LunchHandle", smooth_path([(-0.04, 0.128, 0), (-0.036, 0.152, 0), (0.036, 0.152, 0), (0.04, 0.128, 0)], 2), 0.0045, "cn_ch", 7)
    # on the floor of the bay: soda, a thermos, till rolls
    cn_crate(-0.66, FL, 0.1)
    with sub((-0.27, FL, 0.16)):
        o = revolve("Thermos", [(0.0, 0.0), (0.0, 0.042), (0.012, 0.044), (0.03, 0.044), (0.16, 0.044), (0.175, 0.04), (0.185, 0.032), (0.188, 0.036), (0.24, 0.033), (0.246, 0.028), (0.246, 0.0)], (0, 0, 0), "y", "cn_p", 22)
        cn_band(o, "cn_ch", lambda x, y, z: y > 0.183 or y < 0.011)
    for (x, z, yw) in ((-0.1, 0.12, 20), (0.0, 0.19, -8)):
        with sub((x, FL + 0.0385, z), yaw=yw):
            revolve("TillRoll", [(-0.035, 0.0), (-0.035, 0.0385), (0.035, 0.0385), (0.035, 0.0)], (0, 0, 0), "z", "cn_pa", 20)
            revolve("RollCore", [(0.02, 0.0), (0.02, 0.011), (0.0412, 0.011), (0.0412, 0.0)], (0, 0, 0), "z", "cn_w2", 12)
    # the alarm, under the edge, disconnected
    with sub((-0.82, 0.79, ZD)):
        rb("PanicPlate", -0.05, 0.05, -0.032, 0.04, -0.004, 0.0085, 0.002, "cn_ye")
        revolve("PanicButton", [(0.005, 0.0), (0.005, 0.0185), (0.013, 0.0185), (0.015, 0.0145), (0.026, 0.0135), (0.03, 0.009), (0.031, 0.0)], (0, 0.012, 0), "z", "cn_red", 18)
        cn_text("PANIC", 0.0145, 0, -0.0195, 0.0085, "cn_k", 1)
    cn_cull((T, SH, FL, Y0, Y1, Y2, 0.0))
    colbox(0, -1.0, 1.0, 0.0, 0.94, -0.4, 0.4)


def cn_crate(x, y, z):
    """A wooden crate of warm soda."""
    with sub((x, y, z), yaw=4):
        for (a, b) in ((0.01, 0.075), (0.09, 0.15)):
            for s in (-1, 1):
                bx("CrateSlat", (0, (a + b) / 2, s * 0.108), (0.17, (b - a) / 2, 0.006), "cn_w3")
                bx("CrateSlat", (s * 0.164, (a + b) / 2, 0), (0.006, (b - a) / 2, 0.102), "cn_w3")
        bx("CrateFloor", (0, 0.008, 0), (0.158, 0.006, 0.1), "cn_w")
        for i in range(4):
            for j in range(2):
                if (i, j) in ((2, 1), (0, 0)):
                    continue
                o = revolve("SodaBottle", [(0.013, 0.033), (0.1, 0.033), (0.125, 0.026), (0.155, 0.0125), (0.18, 0.0115), (0.182, 0.0145), (0.194, 0.0145), (0.196, 0.0)], (-0.115 + 0.077 * i, 0, -0.045 + 0.09 * j), "y", "cn_cu", 10)
                cn_band(o, "cn_red", lambda px, py, pz: py > 0.181)
        cn_text("SODA, WARM", 0.026, 0, 0.042, 0.114, "cn_rd", 1, name="CrateText")


def cn_maps(x, y, z):
    """The map rack: bent wire, two tiers of folded maps, a sign on top."""
    with sub((x, y, z)):
        W = 0.185
        tiers = ((0.006, -0.07), (0.105, 0.022))
        for s in (-1, 1):
            sweep_tube("RackWire", smooth_path([(s * W, 0.006, -0.075), (s * W, 0.006, 0.09), (s * W, 0.03, 0.105), (s * W, 0.2, 0.1), (s * W, 0.315, 0.096)], 2), 0.0055, "cn_dk", 8)
            for (a, b) in tiers:
                sweep_tube("RackWire", [(s * W, a + 0.085, b - 0.012), (s * W, a + 0.005, b - 0.004), (s * W, a + 0.005, b + 0.045), (s * W, a + 0.03, 0.1)], 0.0042, "cn_dk", 7)
        for (a, b) in tiers:
            rb("RackTray", -W, W, a, a + 0.006, b - 0.004, b + 0.045, 0.0, "cn_dk")
            for dy in (0.045, 0.085):
                tb("RackRail", (-W, a + dy, b - 0.008 - 0.004 * (dy > 0.05)), (W, a + dy, b - 0.008 - 0.004 * (dy > 0.05)), 0.0042, "cn_dk", 8)
        names = (("HERE", "cn_nv"), ("THERE", "cn_rd"), ("NOT HERE", "cn_p")), (("UPHILL", "cn_or"), None, ("LOST", "cn_dn"))
        for t, row in enumerate(names):
            for i, nm in enumerate(row):
                if nm is None:
                    continue
                for c in range(2 if (t, i) != (0, 1) else 1):
                    with sub((0.122 - 0.122 * i + 0.004 * c, (0.0125, 0.1115)[t], (-0.056, 0.036)[t] + 0.014 * c), pitch=7, roll=(0, 2, -2.5)[i] * (1 - c)):
                        rb("MapFold", -0.045, 0.045, 0.0065, 0.1535, -0.0055, 0.0055, 0.0, "cn_pa")
                        if c == 0:
                            rb("MapCover", -0.052, 0.052, 0.0, 0.16, -0.0118, -0.004, 0.0, nm[1])
                            cn_text(nm[0], 0.0165 if len(nm[0]) < 7 else 0.0125, 0, 0.135, -0.0118, "cn_pa", name="MapText")
                        else:
                            rb("MapCover", -0.052, 0.052, 0.0, 0.16, 0.004, 0.0118, 0.0, nm[1])
        slab("MapSign", rrect(-0.12, 0.12, 0.277, 0.333, 0.012, 3), lambda u, v, w: (u, v, 0.092 + w), -0.005, 0.005, "cn_ye")
        tb("SignBar", (-W, 0.305, 0.1005), (W, 0.305, 0.1005), 0.0045, "cn_dk", 8)
        cn_text("OLD MAPS", 0.03, 0, 0.305, 0.087, "cn_k", -1, res=2, name="MapText")


def cn_register(x, y, z):
    """The till: a drawer box, a body rolled over at the shoulders, keys on its slope, a flag window."""
    with sub((x, y, z)):
        m = "cn_reg"
        rr = [[(a, h, b) for (a, b) in rrect(-0.208 + i, 0.208 - i, -0.2 + i, 0.19 - i, 0.02, 3)] for (h, i) in ((-0.001, 0.006), (0.012, 0.0), (0.078, 0.0), (0.086, 0.004), (0.09, 0.014))]
        loft_rings("TillBase", rr, m, sharp=40)
        rr = [[(a, h, b) for (a, b) in rrect(-0.2105 + i, 0.2105 - i, -0.2025 + i, 0.1925 - i, 0.022, 3)] for (h, i) in ((0.001, 0.004), (0.001, -0.004), (0.0125, -0.004), (0.016, 0.004))]
        loft_rings("TillFoot", rr, "cn_br", cap=False, sharp=40)
        pr = [(0.172, 0.085), (0.176, 0.104), (0.17, 0.121), (0.16, 0.131), (0.06, 0.2035), (0.05, 0.216), (0.043, 0.24), (0.03, 0.262), (0.008, 0.276), (-0.03, 0.282), (-0.075, 0.28), (-0.115, 0.268), (-0.147, 0.246), (-0.168, 0.214), (-0.18, 0.17), (-0.184, 0.12), (-0.184, 0.085)]
        rr = []
        for (a, k) in ((-0.2, 0.86), (-0.1985, 0.915), (-0.193, 0.96), (-0.183, 0.99), (-0.17, 1.0), (0.0, 1.0), (0.17, 1.0), (0.183, 0.99), (0.193, 0.96), (0.1985, 0.915), (0.2, 0.86)):
            rr.append([(a, 0.085 + (h - 0.085) * k, b * k) for (b, h) in pr])
        loft_rings("TillBody", rr, m, sharp=55)
        # the keys
        d, n = Vector((0, 0.0725, -0.1)).normalized(), Vector((0, 0.1, 0.0725)).normalized()
        p0 = Vector((0, 0.131, 0.16))
        tilt = math.degrees(math.atan2(n.z, n.y))
        bedp = lambda u, v, w: tuple(Vector((u, 0, 0)) + p0 + d * v + n * w)
        slab("KeyBed", rrect(-0.165, 0.165, 0.008, 0.117, 0.008, 2), bedp, -0.006, 0.0062, "cn_dk")
        for j in range(4):
            for i in range(6):
                u, v = -0.142 + 0.0385 * i, 0.0235 + 0.026 * j
                if (i, j) == (3, 2):                           # this one stuck to a thumb
                    tb("KeyStem", bedp(u, v, 0.004), bedp(u, v, 0.011), 0.003, "cn_ch", 6)
                    continue
                tb("KeyStem", bedp(u, v, 0.004), bedp(u, v, 0.016 + 0.002 * j), 0.0034, "cn_ch", 4)
                with sub(bedp(u, v, 0.015 + 0.002 * j), pitch=tilt):
                    revolve("Key", [(0.0, 0.012), (0.004, 0.0125), (0.0062, 0.0105), (0.0062, 0.0)], (0, 0, 0), "y", "cn_pa" if i < 4 else "cn_k", 12)
        for (a, b, mk) in ((0.015, 0.058, "cn_red"), (0.068, 0.11, "cn_br")):
            loft_rings("BigKey", [[bedp(u, v, w) for (u, v) in rrect(0.094 + i, 0.154 - i, a + i, b - i, 0.005, 2)] for (w, i) in ((0.004, 0.0), (0.016, 0.0), (0.0185, 0.003))], mk, sharp=40)
        # the flag window, both ways
        ar = lambda i: rrect(-0.15 + i, 0.15 - i, 0.262, 0.337 - i, 0.034 - i * 0.5, 5, 0.004)
        loft_rings("TillCrown", [[(a, h, b) for (a, h) in ar(i)] for (b, i) in ((-0.098, 0.006), (-0.093, 0.0), (-0.017, 0.0), (-0.012, 0.006))], m, sharp=45)
        for s, b, word in ((-1, -0.098, "NO SALE"), (1, -0.012, "NOPE")):
            f = lambda u, v, w, s=s, b=b: (s * u, v, b + s * w)
            W_ = rrect(-0.118, 0.118, 0.2835, 0.3235, 0.008, 3)
            slab("FlagWindow", W_, f, -0.002, 0.0062, "cn_k")
            frame_ring("FlagFrame", W_, f, -0.002, 0.0115, 0.0, "cn_br", grip=0.0075)
            slab("Flag", rrect(-0.072, 0.072, 0.2898, 0.3172, 0.002, 1), f, 0.0047, 0.0125, "cn_pa")
            text_mesh("FlagText", word, 0.021, lambda u, v, w, f=f: f(u, 0.303 + v, 0.0123 + w), 0.0062, "cn_red", 0.02, res=1)
        # customer's side: a maker's plate between brass ribs
        ov = [(0.105 * math.cos(q), 0.148 + 0.031 * math.sin(q)) for q in [2 * math.pi * i / 28 for i in range(28)]]
        slab("MakerPlate", ov, CF(-0.1835), -0.014, 0.005, "cn_br")
        cn_text("KA-CHUNK", 0.0215, 0, 0.148, -0.1885, "cn_rd", -1, bold=0.02, res=2, name="MakerText")
        for (h, b) in ((0.108, -0.184), (0.196, -0.1745), (0.21, -0.1695)):
            tb("TillRib", (-0.152, h, b - 0.002), (0.152, h, b - 0.002), 0.0052, "cn_br", 8)
            for s in (-1, 1):
                ball3("RibEnd", (s * 0.152, h, b - 0.002), 0.0078, "cn_br", 8, rings=4)
        # the crank on its side
        with sub((0.199, 0.165, -0.04)):
            revolve("CrankBoss", [(-0.008, 0.0), (-0.008, 0.028), (0.004, 0.028), (0.009, 0.018), (0.018, 0.015), (0.02, 0.0)], (0, 0, 0), "x", "cn_br", 18)
            sweep_tube("CrankArm", smooth_path([(0.014, 0.0, 0.0), (0.018, -0.028, 0.03), (0.02, -0.048, 0.062)], 3), 0.0068, "cn_br", 9)
            revolve("CrankKnob", [(-0.004, 0.0), (-0.004, 0.0085), (0.008, 0.009), (0.024, 0.0145), (0.038, 0.0125), (0.043, 0.0)], (0.02, -0.048, 0.062), "x", "cn_k", 14)
        # the drawer, out, with the takings
        slab("DrawerSlot", rrect(-0.178, 0.178, 0.0165, 0.079, 0.004, 1), CB(0.19), -0.002, 0.0062, "cn_k")
        z0, z1 = 0.165, 0.352
        rb("TillTray", -0.17, 0.17, 0.0245, 0.0305, z0, z1, 0.0, "cn_st")
        for a in (-0.17, 0.165):
            rb("TillWall", a, a + 0.005, 0.0245, 0.071, z0, z1, 0.0, "cn_st")
        for a in (-0.0605, 0.0555):
            rb("TillWall", a, a + 0.005, 0.0295, 0.064, z0, z1, 0.0, "cn_st")
        rb("TillWall", -0.166, 0.166, 0.0295, 0.06, 0.283, 0.288, 0.0, "cn_st")
        loft_rings("TillFront", [[(a, h, b) for (a, h) in rrect(-0.184 + i, 0.184 - i, 0.0175 + i, 0.083 - i, 0.008, 3)] for (b, i) in ((0.35, 0.0), (0.362, 0.0), (0.3665, 0.0045))], m, sharp=40)
        sweep_tube("TillPull", smooth_path([(-0.045, 0.052, 0.363), (-0.042, 0.05, 0.381), (0.042, 0.05, 0.381), (0.045, 0.052, 0.363)], 2), 0.0058, "cn_br", 8)
        for (a, b, q) in ((-0.115, 0.32, 2), (-0.09, 0.31, 1), (0.115, 0.318, 1)):
            for k in range(q):
                revolve("Coin", [(0.0, 0.0), (0.0, 0.0125), (0.0062, 0.0125), (0.0062, 0.0)], (a + 0.002 * k, 0.0302 + 0.0062 * k, b), "y", "cn_cu" if k else "cn_br", 14)
        with sub((0.0, 0.0302, 0.238), yaw=8):
            rb("IouNote", -0.045, 0.045, 0.0, 0.0065, -0.03, 0.03, 0.0, "cn_ye")
            text_mesh("IouText", "I.O.U.", 0.026, lambda u, v, w: (u, 0.0065 + w, -v), 0.0062, "cn_nv", 0.02, res=1)
