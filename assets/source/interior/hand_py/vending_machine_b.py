# vending_machine_b: the motel lobby's GULPO cooler, about 1960: a round-shouldered steel case, teal over
# cream with three chrome bands, a lit opal header, a narrow glass door with the bottles' necks in it,
# a coin head with a crank, the opener and its cap catcher. Rusting from the feet up. Front to -z.
exec(open(ROOT + "assets/source/interior/hand_py/vending_machine.py", encoding="utf-8").read())      # vm_ helpers
COLORS.update(roles({"vb_tl": "bronze", "vb_cr": "wall_cream", "vb_ch": "steel_lt", "vb_cd": "steel", "vb_dk": "steel_dk", "vb_bk": "black", "vb_rd": "red_dk", "vb_gl": "green_deep", "vb_bn": "maroon", "vb_or": "copper", "vb_am": "amber",
                     "vb_pa": "paper", "vb_gask": "rubber", "vb_wh": "white", "vb_in": "gunmetal", "vb_rk": "stone_dk"}))
EMIT.update(roles({"fridge_light": "bulb"}))       # the exact name matters: arena_time_of_day.gd GLOW_SOFT keeps it under the bloom
EMIT_STRENGTH.update({"fridge_light": 0.65})


def vb_bottle(u, v, z, mk, cap):
    """A soda bottle lying in its rack, neck to the reader: waisted glass, a crimped cap."""
    revolve("Bottle", [(0.11, 0.0), (0.11, 0.028), (0.102, 0.031), (0.05, 0.029), (0.01, 0.031), (-0.02, 0.0285), (-0.045, 0.019), (-0.065, 0.0135), (-0.094, 0.0118), (-0.096, 0.0142), (-0.103, 0.0142), (-0.104, 0.0)], (-u, v, z), "z", mk, 20)
    revolve("BottleCap", [(-0.0985, 0.0), (-0.0985, 0.0168), (-0.1035, 0.0163), (-0.1095, 0.0142), (-0.1115, 0.0115), (-0.112, 0.0)], (-u, v, z), "z", cap, 28, mods=lambda i, k: (0.0011 if i % 2 else -0.0004) if k in (1, 2) else 0.0, sharp=60)


def vb_bead(base, poly, z, r, mk, sides=10):
    """A round bead along a closed outline that lies flat at z: its section never twists."""
    a, b = offset2d(poly, 1.0), poly
    rr = []
    for (p, q) in zip(b, a):
        n = (Vector(q) - Vector(p)).normalized()
        rr.append([(p[0] + n.x * r * math.cos(t), p[1] + n.y * r * math.cos(t), z + r * math.sin(t)) for t in (2 * math.pi * k / sides for k in range(sides))])
    return weld(loft_rings(base, rr + [rr[0]], mk, cap=False, sharp=50))


def vending_machine_b():
    at()
    ZF = -0.372
    F = lambda z0: (lambda u, v, w: (-u, v, z0 - w))
    D = F(ZF)
    out = lambda i: rrect(-0.495 + i, 0.495 - i, 0.085 + i, 1.915 - i, max(0.02, 0.135 - i), 12, max(0.012, 0.05 - i * 0.6))
    prof = ((0.0, -0.3), (0.0025, -0.318), (0.009, -0.335), (0.0195, -0.35), (0.033, -0.3615), (0.047, -0.3685), (0.058, -0.372))
    BAND = 0.47

    def enamel(o, seed, base="vb_tl", L=0.075):
        """Teal over cream, split along the chrome; rust from the feet up."""
        densify(o, L)

        def g(p):
            return 0.5 * N3(p, 4.2, seed) + 0.12 * N3(p, 12, seed + 3) - 0.62 + 0.95 * max(0.0, 1 - (p.y - 0.085) / 0.2)
        fine(o, g, L=0.03, reach=0.09)
        paint_rules(o, [("vb_cr", lambda p, n: BAND - p.y, [base]), ("stain", lambda p, n: g(p) + 0.08, [base, "vb_cr"]), ("rust", lambda p, n: g(p) - 0.05, ["stain"])])
        return vm_crisp(o)
    # --- the shell: one skin from the back round the shoulders to the chrome line on the face -----------------------------
    ring = lambda i, z: [(x, y, z) for (x, y) in out(i)]
    back = ((0.004, 0.375), (0.0, 0.355), (0.0, 0.02))
    o = obj_from("Shell", skin([ring(i, z) for (i, z) in back + prof], closed=True), ["vb_tl"], sharp=40)
    densify(o, 0.07)
    for v in o.data.vertices:
        p = b2g(v.co)
        if abs(p.x) > 0.494 and -0.28 < p.z < 0.34:
            k = vm_bump(p.z, p.y, (-0.08, 0.78, 0.1, 0.13, 0.017)) if p.x < 0 else vm_bump(p.z, p.y, (0.1, 1.12, 0.09, 0.1, 0.014), (-0.15, 0.3, 0.07, 0.07, 0.012))
            v.co.x -= math.copysign(k, p.x)
    enamel(o, 3)
    loft_rings("ShellBack", [ring(i, z) for (i, z) in ((0.0045, 0.369), (0.004, 0.375), (0.012, 0.383), (0.03, 0.387))], "vb_tl", sharp=50)
    BU0, BU1, BV0, BV1 = -0.4, -0.135, 0.56, 1.42                # the bottle door's opening
    hole = rrect(BU0, BU1, BV0, BV1, 0.03, 6)
    o = plate("Face", out(0.058), [hole[::-1]], D, -0.03, 0.0, "vb_tl", sharp=40)
    densify(o, 0.05)
    for v in o.data.vertices:       # a knock beside the cap catcher
        p = b2g(v.co)
        if p.z < ZF + 0.002:
            v.co.y -= vm_bump(-p.x, p.y, (0.355, 0.8, 0.055, 0.09, 0.014))
    enamel(o, 8, L=0.05)
    vb_bead("FaceBead", out(0.058), ZF, 0.0075, "vb_ch")
    for y in (BAND - 0.024, BAND, BAND + 0.024):                  # the bands follow the skin round both corners
        side = [(0.495 - i, y, z) for (i, z) in ((0.0, 0.35), (0.0, 0.02)) + prof]
        sweep_tube("Band", side + [(0.0, y, ZF)] + [(-x, yy, z) for (x, yy, z) in side[::-1]], 0.0072, "vb_ch", 10)
    # --- feet: splayed and eaten --------------------------------------------------------------------------------------------
    for (x, z) in ((-0.4, -0.27), (0.4, -0.27), (-0.4, 0.29), (0.4, 0.29)):
        o = revolve("Foot", [(0.0, 0.0), (0.0, 0.024), (0.005, 0.0255), (0.016, 0.0235), (0.06, 0.034), (0.08, 0.045), (0.09, 0.05), (0.092, 0.0)], (x, 0, z), "y", "vb_ch", 24)
        densify(o, 0.02)
        paint_rules(o, [("stain", lambda p, n: 0.05 - p.y + 0.035 * N3(p, 18, x * 9 + z), ["vb_ch"]), ("rust", lambda p, n: 0.03 - p.y + 0.035 * N3(p, 18, x * 9 + z), ["stain"])])
    # --- header: an opal panel in a chrome frame, lit from behind -----------------------------------------------------------------
    HV = 1.655
    hd = lambda i: rrect(-0.36 + i, 0.36 - i, HV - 0.142 + i, HV + 0.142 - i, 0.075 - i * 0.6, 10)
    rr = [[D(u, v, w) for (u, v) in hd(i)] for (i, w) in ((0.0, -0.002), (0.0, 0.012), (0.004, 0.019), (0.011, 0.0225), (0.018, 0.019), (0.0215, 0.011), (0.0215, -0.002), (0.0, -0.002))]
    weld(loft_rings("HeaderFrame", rr, "vb_ch", cap=False, sharp=50))
    noback(loft_rings("HeaderLit", [[D(u, v, w) for (u, v) in hd(i)] for (i, w) in ((0.02, -0.002), (0.02, 0.006), (0.027, 0.0105), (0.038, 0.013), (0.05, 0.0135))], "fridge_light", sharp=50))
    sh = 0.22
    text_mesh("HeaderName", "GULPO", 0.135, lambda u, v, w: D(u + sh * v, HV + 0.03 + v, w + 0.0133), 0.0065, "vb_rd", bold=0.05, res=6)
    text_mesh("HeaderSub", "COLD. MOSTLY.", 0.034, lambda u, v, w: D(u + sh * v, HV - 0.083 + v, w + 0.0133), 0.0065, "vb_gl", bold=0.025, res=3)
    # --- bottle door --------------------------------------------------------------------------------------------------------------
    for (n_, u0, u1, v0, v1, z0, z1) in (("BinBack", -0.42, -0.115, 0.54, 1.44, 0.04, 0.052), ("BinSide", -0.42, -0.409, 0.54, 1.44, -0.345, 0.05), ("BinSide", -0.126, -0.115, 0.54, 1.44, -0.345, 0.05),
                                        ("BinTop", -0.415, -0.12, 1.429, 1.44, -0.345, 0.05), ("BinFloor", -0.415, -0.12, 0.54, 0.551, -0.345, 0.05)):
        rb(n_, -u1, -u0, v0, v1, z0, z1, 0.0, "vb_in")
    UU, VV = (-0.333, -0.202), [0.632 + 0.1195 * j for j in range(7)]
    holes = [[(u + 0.036 * math.cos(2 * math.pi * q / 24), v + 0.036 * math.sin(2 * math.pi * q / 24)) for q in range(24)] for u in UU for v in VV]
    plate("Rack", rrect(-0.409, -0.126, 0.551, 1.429, 0.002, 1), holes, F(-0.262), -0.006, 0.0, "vb_rk", sharp=40)
    kinds = [("vb_gl", "vb_rd"), ("vb_bn", "vb_am"), ("vb_or", "vb_wh"), ("vb_bn", "vb_rd"), None, ("vb_gl", "vb_am"), ("vb_or", "vb_rd"),
             ("vb_bn", "vb_wh"), ("vb_gl", "vb_rd"), None, ("vb_or", "vb_am"), ("vb_gl", "vb_wh"), ("vb_bn", "vb_rd"), None]
    for k, (u, v) in enumerate((u, v) for u in UU for v in VV):
        noback(weld(loft_rings("RackCollar", [[(-u + r_ * math.cos(2 * math.pi * q / 24), v + r_ * math.sin(2 * math.pi * q / 24), -0.262 + h) for q in range(24)] for (h, r_) in ((0.002, 0.0355), (0.002, 0.0425), (-0.004, 0.0435), (-0.0095, 0.0405), (-0.0095, 0.0365), (0.002, 0.0355))], "vb_ch", cap=False)))
        if kinds[k]:
            vb_bottle(u, v - 0.0035, -0.24, *kinds[k])
    dr = lambda i: rrect(BU0 - 0.022 + i, BU1 + 0.022 - i, BV0 - 0.022 + i, BV1 + 0.022 - i, max(0.01, 0.045 - i * 0.6), 8)
    weld(loft_rings("DoorFrame", [[D(u, v, w) for (u, v) in dr(i)] for (i, w) in ((0.0, -0.002), (0.0, 0.014), (0.004, 0.019), (0.012, 0.021), (0.03, 0.021), (0.036, 0.0175), (0.0375, 0.012), (0.0375, -0.004), (0.02, -0.004), (0.0, -0.002))], "vb_ch", cap=False, sharp=50))
    noback(frame_ring("DoorRubber", dr(0.036), D, -0.004, 0.0105, 0.009, "vb_gask", grip=0.0))
    slab("DoorGlass", dr(0.0418), D, 0.0, 0.0035, "city_glass")
    for v in (0.68, 1.3):
        tb("DoorHinge", D(BU0 - 0.027, v - 0.035, 0.011), D(BU0 - 0.027, v + 0.035, 0.011), 0.0095, "vb_cd", 16)
        for s in (-1, 1):
            tb("DoorHinge", D(BU0 - 0.027, v + s * 0.034, 0.011), D(BU0 - 0.027, v + s * 0.043, 0.011), 0.0065, "vb_ch", 14)
    HU = BU1 + 0.006
    sweep_tube("DoorPull", smooth_path([D(HU, 0.9, 0.014), D(HU, 0.903, 0.034), D(HU, 0.925, 0.044), D(HU, 1.0, 0.046), D(HU, 1.075, 0.044), D(HU, 1.097, 0.034), D(HU, 1.1, 0.014)], 4), 0.0085, "vb_ch", 14)
    for v in (0.9, 1.1):
        tb("DoorPullFoot", D(HU, v, 0.018), D(HU, v, 0.028), 0.0135, "vb_ch", 18)
    # --- coin head: a chrome shield, its slot, the crank, what it costs now -----------------------------------------------------------
    CU = 0.165
    sd_ = lambda i: rrect(CU - 0.125 + i, CU + 0.125 - i, 1.13 + i, 1.425 - i, 0.04 - i * 0.6, 8, 0.1 - i * 0.6)
    loft_rings("CoinHead", [[D(u, v, w) for (u, v) in sd_(i)] for (i, w) in ((0.0, -0.002), (0.0, 0.007), (0.004, 0.012), (0.01, 0.014), (0.014, 0.0145))], "vb_ch", sharp=50)
    H = F(ZF - 0.0145)
    slab("PricePlate", rrect(CU - 0.088, CU + 0.088, 1.343, 1.4, 0.008, 4), H, -0.002, 0.0065, "vb_rd")
    text_mesh("PriceText", "10 CENTS", 0.026, lambda u, v, w: H(CU + u, 1.3715 + v, w + 0.0063), 0.0063, "vb_pa", bold=0.02, res=3)
    tag = lambda u, v, w: H(CU - 0.012 + u * math.cos(0.1) - v * math.sin(0.1), 1.303 + u * math.sin(0.1) + v * math.cos(0.1), w)
    noback(slab("PriceNote", rrect(-0.084, 0.084, -0.021, 0.021, 0.002, 1), tag, -0.001, 0.0066, "vb_am"))
    text_mesh("PriceNoteText", "OR ONE TOOTH", 0.0148, lambda u, v, w: tag(u, v, w + 0.0064), 0.0063, "vb_bk", bold=0.015, res=2)
    revolve("SlotRose", [(0.0, 0.0), (0.0, 0.026), (-0.006, 0.026), (-0.011, 0.021), (-0.0115, 0.0)], H(CU - 0.062, 1.222, 0.001), "z", "vb_cd", 24)
    q = H(CU - 0.062, 1.222, 0)
    rb("CoinSlit", q[0] - 0.003, q[0] + 0.003, 1.208, 1.236, q[2] - 0.0182, q[2] - 0.008, 0.001, "vb_bk")
    revolve("CrankRose", [(0.0, 0.0), (0.0, 0.04), (-0.005, 0.04), (-0.01, 0.034), (-0.012, 0.018), (-0.024, 0.015), (-0.027, 0.011), (-0.0275, 0.0)], H(CU + 0.04, 1.215, 0.001), "z", "vb_cd", 30)
    with sub(H(CU + 0.04, 1.215, 0.0262), roll=-38):
        loft_rings("Crank", [[(x, y, z) for (x, z) in rrect(-a, a, -0.0045, 0.0045, 0.003, 3)] for (y, a) in ((-0.016, 0.007), (-0.012, 0.011), (0.0, 0.0125), (0.045, 0.008), (0.068, 0.0095), (0.075, 0.006))], "vb_ch", sharp=50)
        revolve("CrankKnob", [(0.0, 0.0), (0.0, 0.007), (-0.003, 0.0105), (-0.008, 0.0115), (-0.011, 0.009), (-0.0125, 0.0)], (0, 0.062, -0.004), "z", "vb_bk", 20)
    # coin return: a spun cup on the face
    revolve("ReturnCup", [(0.0, 0.0), (0.0, 0.038), (-0.01, 0.038), (-0.0155, 0.034), (-0.0155, 0.029), (-0.008, 0.0265), (-0.0075, 0.0)], D(CU + 0.19, 1.2, 0.001), "z", "vb_ch", 32)
    revolve("ReturnDark", [(0.0, 0.0), (0.0, 0.0258), (-0.0065, 0.0258), (-0.0065, 0.0)], D(CU + 0.19, 1.2, 0.0085), "z", "vb_bk", 28)
    slab("ReturnPlate", rrect(CU + 0.14, CU + 0.24, 1.262, 1.302, 0.006, 3), D, -0.002, 0.0065, "vb_cr")
    text_mesh("ReturnText", "RETURN", 0.0165, lambda u, v, w: D(CU + 0.19 + u, 1.282 + v, w + 0.0063), 0.0063, "vb_rd", bold=0.015, res=2)
    # --- the opener and the cap catcher under it -------------------------------------------------------------------------------------------
    OV = 0.985
    op = lambda i: rrect(CU - 0.05 + i, CU + 0.05 - i, OV - 0.062 + i, OV + 0.06 - i, 0.024 - i * 0.5, 7)
    loft_rings("OpenerPlate", [[D(u, v, w) for (u, v) in op(i)] for (i, w) in ((0.0, -0.002), (0.0, 0.006), (0.003, 0.009), (0.007, 0.01))], "vb_cd", sharp=50)
    O_ = F(ZF - 0.01)
    arc = [O_(CU + 0.027 * math.cos(math.radians(a)), OV - 0.002 + 0.03 * math.sin(math.radians(a)), 0.013 + 0.009 * max(0.0, math.sin(math.radians(a)))) for a in range(-24, 205, 12)]
    sweep_tube("OpenerHood", arc, 0.0088, "vb_ch", 12)
    for p_ in (arc[0], arc[-1]):
        tb("OpenerHoodFoot", (p_[0], p_[1], ZF - 0.006), (p_[0], p_[1], p_[2] - 0.002), 0.0088, "vb_ch", 14)
    rb("OpenerTooth", -CU - 0.012, -CU + 0.012, OV - 0.02, OV - 0.004, ZF - 0.0235, ZF - 0.006, 0.003, "vb_dk")
    for (u, v) in ((-0.036, 0.045), (0.036, 0.045), (-0.036, -0.048), (0.036, -0.048)):
        tb("OpenerScrew", O_(CU + u, OV + v, -0.002), O_(CU + u, OV + v, 0.0062), 0.0065, "vb_dk", 12)
    cb = lambda i, v, dep, bk=-0.004: [D(u, v, w) for (u, w) in ((CU - 0.1 + i, bk), (CU - 0.1 + i, dep - 0.016), (CU - 0.097 + i, dep - 0.006), (CU - 0.088 + i, dep), (CU + 0.088 - i, dep), (CU + 0.097 - i, dep - 0.006), (CU + 0.1 - i, dep - 0.016), (CU + 0.1 - i, bk))]
    o = loft_rings("CapBox", [cb(0.024, 0.655, 0.03), cb(0.018, 0.662, 0.038), cb(0.0, 0.8, 0.05), cb(-0.002, 0.806, 0.0525), cb(-0.002, 0.813, 0.0525), cb(0.004, 0.815, 0.0465, 0.0068), cb(0.005, 0.806, 0.0455, 0.0068), cb(0.013, 0.755, 0.0395, 0.0068)], "vb_ch", sharp=45)
    paint_rules(o, [("vb_bk", lambda p, n: 1.0 if n.y > 0.8 and p.y < 0.78 else -1.0, ["vb_ch"])])
    text_mesh("CapBoxText", "CAPS", 0.04, lambda u, v, w: D(CU + u, 0.735 + v, w + 0.05 - (0.8 - 0.735 - v) * 0.087 + 0.0002), 0.0062, "vb_rd", bold=0.04, res=4)
    for (k, (u, w, t)) in enumerate(((-0.06, 0.02, 12), (-0.02, 0.022, -18), (0.02, 0.019, 20), (0.062, 0.021, -9))):     # somebody's afternoon
        with sub(D(CU + u, 0.765 + 0.006 * (k % 2), w), roll=t, pitch=t * 0.7):
            revolve("LooseCap", [(-0.012, 0.0), (0.0, 0.0172), (0.004, 0.0165), (0.0095, 0.014), (0.011, 0.0)], (0, 0, 0), "y", ("vb_rd", "vb_am", "vb_wh", "vb_rd")[k], 28, mods=lambda i, j: (0.001 if i % 2 else -0.0005) if j in (1, 2) else 0.0, sharp=60)
    # --- low front: the crimped badge between two sets of vents -------------------------------------------------------------------------------
    R_ = 0.135
    crimp = lambda i, k: (0.0045 if (i // 2) % 2 else -0.002) if k in (1, 2, 3) else 0.0
    revolve("Badge", [(0.001, 0.0), (0.001, R_), (-0.005, R_), (-0.01, R_ - 0.004), (-0.019, R_ - 0.018), (-0.0225, R_ - 0.034), (-0.0225, 0.0)], (0.0, 0.285, ZF), "z", "vb_rd", 96, mods=crimp, sharp=60)
    text_mesh("BadgeText", "GULP", 0.058, lambda u, v, w: D(u + sh * v, 0.305 + v, w + 0.0223), 0.0065, "vb_pa", bold=0.05, res=5)
    text_mesh("BadgeSub", "OR DON'T", 0.023, lambda u, v, w: D(u + sh * v, 0.243 + v, w + 0.0223), 0.0062, "vb_am", bold=0.02, res=3)
    for s in (-1, 1):
        for k in range(5):
            v = 0.2 + 0.036 * k
            noback(slab("Vent", rrect(s * 0.275 - 0.088, s * 0.275 + 0.088, v - 0.0075, v + 0.0075, 0.0074, 6), D, -0.02, 0.0064, "vb_bk"))
            rr = [[D(u_, v_, w) for (u_, v_) in rrect(s * 0.275 - 0.094, s * 0.275 + 0.094, v - 0.0015 + a, v + 0.0135, min(0.006, (0.015 - a) / 2.2), 4)] for (a, w) in ((0.0, -0.016), (0.001, 0.009), (0.004, 0.014))]
            noback(loft_rings("VentLip", rr, "vb_cr", sharp=50))
    # --- sides: painted lettering ------------------------------------------------------------------------------------------------------------------
    for s in (-1, 1):
        sx = lambda w: s * (0.495 + w)
        text_mesh("SideName", "GULPO", 0.15, lambda u, v, w: (sx(w), 1.5 + v, 0.03 - s * (u + sh * v)), 0.0062, "vb_cr", bold=0.05, res=5)
        text_mesh("SideSub", "IT'S WET", 0.062, lambda u, v, w: (sx(w), 1.365 + v, 0.03 - s * (u + sh * v)), 0.0062, "vb_cr", bold=0.02, res=3)
    colbox(0, -0.5, 0.5, 0.0, 1.92, -0.4, 0.39)
