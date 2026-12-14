# The sniper, rebuilt to the photo statue's standard (keter, 2026-12-13). A scavenged long-range
# bolt gun: one carved thumbhole stock in hand-sprayed green camo, a steel receiver bedded into it,
# a fluted barrel with kill rings and a ported brake, a big turned scope on a slotted rail, a folded
# bipod strapped under the front, a foam cheek rest taped on and spare rounds on a leather cuff.
# References: creation-reference weapons/sniper (several real rifles; none is copied).
# What the game relies on stays put: the muzzle, the scope line, the bolt housing with its port and
# slots (weapon_model_check knows their angles), the bolt's and the round's pivots, the grip.
COLORS.update({
    "sn_green": (0.135, 0.36, 0.135), "sn_green_lt": (0.25, 0.50, 0.20), "sn_green_dk": (0.045, 0.145, 0.06), "sn_camo": (0.34, 0.31, 0.13),
    "sn_wood": (0.40, 0.21, 0.085), "sn_wood_dk": (0.20, 0.095, 0.04), "sn_pocket": (0.03, 0.045, 0.03),
    "sn_steel": (0.150, 0.158, 0.176), "sn_house": (0.25, 0.26, 0.275), "sn_barrel": (0.088, 0.092, 0.104), "sn_scope": (0.060, 0.062, 0.070),
    "sn_scope_lt": (0.15, 0.155, 0.17), "sn_lens": (0.10, 0.30, 0.46), "sn_lens_lt": (0.42, 0.70, 0.86),
    "sn_foam": (0.085, 0.083, 0.08), "sn_foam_lt": (0.17, 0.165, 0.155), "sn_cord": (0.40, 0.31, 0.17), "sn_cord_dk": (0.20, 0.145, 0.075),
    "sn_strap": (0.13, 0.125, 0.085), "sn_strap_lt": (0.24, 0.225, 0.15), "sn_copper": (0.62, 0.29, 0.13),
})
METAL |= {"sn_steel", "sn_house", "sn_barrel", "sn_scope", "sn_scope_lt", "sn_lens", "sn_lens_lt", "sn_copper"}


def _rub_sn(p):
    """Where hands, a shoulder and window sills have rubbed the paint off."""
    s = 0.0
    for (c, rad, w) in (((0, -0.045, -0.40), 0.05, 0.30), ((0.03, 0.0, -0.25), 0.04, 0.30), ((-0.03, -0.01, -0.33), 0.045, 0.34), ((0, -0.095, 0.17), 0.04, 0.34),
                        ((0, 0.03, 0.335), 0.035, 0.42), ((0, -0.085, 0.335), 0.04, 0.46), ((0.028, -0.02, 0.15), 0.035, 0.30), ((-0.03, -0.03, 0.02), 0.035, 0.28)):
        s = max(s, w * max(0.0, 1.0 - (Vector(p) - Vector(c)).length / rad) ** 0.6)
    return s


def _off_sn(q):
    return q.edge * 1.3 + 0.62 * grain(q.p, 44, 21.0, 18) + 0.2 * grain(q.p, 150, 21.0, 60) + _rub_sn(q.p) + 0.06


WEAR.update({
    "sn_green": [
        ("sn_green_lt", lambda q: 0.35 * q.n[1] + 0.6 * grain(q.p, 20, 4.0, 9) - 0.42),
        ("sn_camo", lambda q: 0.9 * grain((q.p[0], q.p[1], q.p[2] + 0.6 * q.p[1]), 17, 13.0, 15) - 0.24),    # sprayed blotches, leaning
        ("sn_green_dk", lambda q: 0.9 * grain((q.p[0], q.p[1], q.p[2] - 0.5 * q.p[1]), 19, 33.0, 16) - 0.30),
        ("sn_green_dk", lambda q: _off_sn(q) - 0.62),
        ("sn_wood", lambda q: _off_sn(q) - 0.69),
        ("sn_wood_dk", lambda q: _off_sn(q) + 0.35 * grain(q.p, 120, 9, 14) - 1.0),
    ],
    "sn_steel": _steel(41.0, scuff=0.26, rust=0.20), "sn_house": [("sg_bare", lambda q: q.edge * 1.2 + 0.6 * grain(q.p, 70, 3, 14) - 0.66), ("sg_rust", lambda q: 0.9 * grain(q.p, 36, 8, 20) - 0.78)],
    "sn_barrel": _steel(47.0, scuff=-0.02, rust=0.12),
    "sn_scope": [("sn_scope_lt", lambda q: q.edge * 1.5 + 0.55 * grain(q.p, 60, 17, 26) - 0.66), ("sg_bare", lambda q: q.edge * 1.5 + 0.6 * grain(q.p, 95, 19, 50) - 1.05)],
    "sn_lens": [("sn_lens_lt", lambda q: q.p[0] * 0.75 + (q.p[1] - 0.085) - 0.009)],
    "sn_foam": [("sn_foam_lt", lambda q: q.edge * 0.9 + 0.7 * grain(q.p, 70, 6) - 0.55)],
    "sn_cord": [("sn_cord_dk", lambda q: 0.7 * grain(q.p, 60, 3) + 1.0 * min(q.nook, 0.5) - 0.42)],
    "sn_strap": [("sn_strap_lt", lambda q: q.edge * 0.9 + 0.6 * grain(q.p, 80, 8) - 0.5)],
})


def _cartridge(c, axis, flip, p, s=1.0):
    """One rifle round about c: rimmed, necked brass and a copper bullet."""
    k = {"y": 1, "z": 2}[axis]

    def at(h):
        return c[k] + (h if flip else -h) * s
    case = [(-0.0300, 0.0), (-0.0300, 0.0062), (-0.0293, 0.0071), (-0.0280, 0.0073), (-0.0268, 0.0071), (-0.0262, 0.0062), (-0.0250, 0.0062), (-0.0240, 0.0074), (0.0130, 0.0071),
            (0.0165, 0.0066), (0.0205, 0.0047), (0.0225, 0.0044), (0.0290, 0.0044), (0.0293, 0.0040), (0.0293, 0.0)]
    keep(turned([(at(h), r * s) for (h, r) in case], c, "sg_brass", axis, sides=20), p=p, fine=0.012)
    tip = [(0.0270, 0.0), (0.0270, 0.0039), (0.0340, 0.0039), (0.0400, 0.0034), (0.0450, 0.0025), (0.0485, 0.0014), (0.0500, 0.0006), (0.0502, 0.0)]
    keep(turned([(at(h), r * s) for (h, r) in tip], c, "sn_copper", axis, sides=18), p=p, fine=0.012)


def sniper():
    CY, BB, SY = 0.030, 0.012, 0.085              # the bolt's, the barrel's and the scope's height
    # ---- stock: front, wrist, thumbhole grip and butt melted into one carved piece
    main = [(-0.462, 0.0265, -0.038, 0.007, 0.010, 0.016), (-0.435, 0.0310, -0.045, 0.012, 0.010, 0.017), (-0.310, 0.0330, -0.049, 0.014, 0.010, 0.018), (-0.190, 0.0330, -0.048, 0.014, 0.010, 0.018),
            (-0.090, 0.0325, -0.046, 0.010, 0.009, 0.016), (0.030, 0.0320, -0.044, 0.009, 0.009, 0.014), (0.105, 0.0300, -0.043, 0.010, 0.010, 0.014), (0.150, 0.0265, -0.042, 0.0125, 0.012, 0.014),
            (0.195, 0.0245, -0.046, 0.0135, 0.013, 0.014), (0.222, 0.0245, -0.074, 0.026, 0.014, 0.015), (0.255, 0.0260, -0.094, 0.0335, 0.015, 0.016), (0.336, 0.0275, -0.092, 0.0340, 0.016, 0.018)]
    G0, G1 = Vector((0, -0.028, 0.083)), Vector((0, -0.1165, 0.112))
    ax = (G1 - G0).normalized()
    fw = Vector((0, ax.z, -ax.y))

    def grip_at(x, y, t):
        q = G0 + ax * t + fw * y
        return (x, q.y, q.z)
    ln = (G1 - G0).length
    gst = [(0.0, 0.0240, -0.0215, 0.030, 0.015, 0.012), (0.030, 0.0195, -0.0185, 0.0220, 0.014, 0.012), (0.060, 0.0200, -0.0210, 0.0205, 0.014, 0.013), (ln, 0.0215, -0.0215, 0.0250, 0.014, 0.013)]
    rail = [(0.110, 0.0140, -0.1120, -0.0900, 0.009, 0.010), (0.160, 0.0155, -0.1060, -0.0850, 0.009, 0.010), (0.205, 0.0180, -0.1000, -0.0780, 0.010, 0.011), (0.250, 0.0215, -0.0960, -0.0600, 0.012, 0.014)]
    wood = merge([skin(main, "sn_green", step=0.007, ends=(0.006, 0.0015)), skin(gst, "sn_green", step=0.006, ends=(0.002, 0.006), frame=lambda x, y, z: grip_at(x, y, z)),
                  skin(rail, "sn_green", step=0.006, ends=0.004)], voxel=0.0028, smooth=7, ratio=0.10)
    cuts = []
    for s in (-1, 1):                              # cooling slots let into the front, leaning
        for z in (-0.4100, -0.3700, -0.3300, -0.2270, -0.1870):
            cuts.append(side_plate(fillet([(z - 0.012, -0.027), (z + 0.002, -0.027), (z + 0.012, 0.000), (z - 0.002, 0.000)], 0.0058, 5), min(s * 0.0235, s * 0.05), max(s * 0.0235, s * 0.05), "sn_pocket"))
    keep(carve(wood, cuts), bevel=0.0014, seg=2, deg=52, fine=0.018, edge=0.7)
    # cord wound round the grip
    keep(skin(gst, "sn_cord", step=0.0011, ends=0.0010, z0=0.034, z1=ln - 0.012, frame=lambda x, y, z: grip_at(x, y, z + 0.10 * y),
              grow=lambda z: 0.0004 + 0.0018 * abs(math.sin(math.pi * z / 0.0056)) ** 0.6), fine=0.012)

    # ---- receiver: one steel body bedded in the stock, cut away round the bolt's port and handle
    rec = [(-0.176, 0.0235, -0.022, 0.0340, 0.014, 0.008), (-0.158, 0.0265, -0.022, 0.0400, 0.014, 0.008), (0.100, 0.0265, -0.022, 0.0400, 0.014, 0.008), (0.134, 0.0250, -0.022, 0.0360, 0.014, 0.008)]
    body = skin(rec, "sn_steel", step=0.014, ends=(0.004, 0.004), n=7)
    cut = [side_plate(fillet([(0.0275, 0.0115), (0.16, 0.0115), (0.16, 0.07), (0.0275, 0.07)], [0.004, 0, 0, 0], 4), -0.0158, 0.06, "sn_steel"),
           side_plate(fillet([(-0.150, 0.0225), (-0.030, 0.0225), (-0.030, 0.0250), (-0.150, 0.0250)], 0.0011, 3), 0.0258, 0.04, "sg_dark"),
           side_plate(fillet([(-0.150, 0.0225), (0.112, 0.0225), (0.112, 0.0250), (-0.150, 0.0250)], 0.0011, 3), -0.04, -0.0258, "sg_dark")]
    keep(carve(body, cut), bevel=0.0012, seg=2, fine=0.012, deg=38)
    # bolt housing: a tube with the port, the handle's slot and the slot it slides back along
    house = turned([(-0.135, 0.0), (-0.135, 0.0195), (-0.1325, 0.0215), (-0.130, 0.0220), (0.1875, 0.0220), (0.1893, 0.0214), (0.190, 0.0200), (0.190, 0.0)], (0, CY, 0), "sn_house", sides=48)
    keep(carve(house, [tube("Cut", (0, CY, 0.03), (0, CY, 0.2), 0.013, "sg_dark", sides=32), sector(0.0, CY, 0.03, 0.11, 20.0, 110.0, 0.03, "sn_house"),
                       sector(0.0, CY, 0.071, 0.089, -33.0, 21.0, 0.03, "sn_house"), sector(0.0, CY, 0.109, 0.2, 30.0, 66.0, 0.03, "sn_house")]), bevel=0.0007, seg=2, fine=0.010, deg=38)
    for (y, z, a) in ((0.002, -0.125, 20), (0.002, 0.012, -40)):
        for s in (-1, 1):
            _pin(s * 0.0330, y - 0.006, z, 0.0056, slot=a * s)

    # ---- barrel: a heavy fluted tube with painted kill rings, and a ported brake with a real bore
    fl = [(-0.14, 0.0), (-0.14, 0.0205), (-0.200, 0.0200), (-0.235, 0.0180), (-0.480, 0.0176), (-0.496, 0.0175), (-0.512, 0.0174), (-0.60, 0.0173), (-0.69, 0.0172), (-0.748, 0.0171), (-0.764, 0.0170), (-0.780, 0.0170), (-0.842, 0.0168), (-0.842, 0.0)]
    dip = {6: 0.0030, 7: 0.0032, 8: 0.0032, 9: 0.0030, 5: 0.0012, 10: 0.0012}
    keep(turned(fl, (0, BB, 0), "sn_barrel", sides=48, mods=lambda i, k: -dip.get(k, 0.0) * max(0.0, math.cos(6 * 2 * math.pi * (i + 0.5) / 48)) ** 0.7), fine=0.016)
    for k in range(4):
        z = -0.791 - 0.0085 * k
        keep(turned([(z, 0.0150), (z, 0.01735), (z - 0.0005, 0.0177), (z - 0.0040, 0.0177), (z - 0.0045, 0.01735), (z - 0.0045, 0.0150)], (0, BB, 0), "sg_white", sides=36), fine=0.02)
    br = [(-0.8300, 0.0), (-0.8300, 0.0195), (-0.8315, 0.0215), (-0.8345, 0.0222), (-0.8385, 0.0222), (-0.8400, 0.0212), (-0.8415, 0.0222), (-0.8440, 0.0248), (-0.8470, 0.0256), (-0.8960, 0.0256), (-0.9005, 0.0248), (-0.9035, 0.0228), (-0.9050, 0.0198),
          (-0.9050, 0.0125), (-0.9035, 0.0106), (-0.9010, 0.0098), (-0.858, 0.0098), (-0.858, 0.0)]
    brake = turned(br, (0, BB, 0), "sn_steel", sides=48)
    ports = [side_plate(fillet([(z - 0.0048, BB - 0.013), (z + 0.0016, BB - 0.013), (z + 0.0048, BB + 0.013), (z - 0.0016, BB + 0.013)], 0.0028, 4), min(s * 0.006, s * 0.04), max(s * 0.006, s * 0.04), "sg_dark") for s in (-1, 1) for z in (-0.8560, -0.8715, -0.8870)]
    keep(carve(brake, ports), bevel=0.0010, seg=2, fine=0.011, deg=38, edge=0.7)

    # ---- scope: rail, two split rings, tube with bells and hood, glass set back, three turrets
    rl = side_plate(fillet([(-0.152, 0.045), (0.0265, 0.045), (0.0265, 0.0590), (-0.152, 0.0590)], [0, 0, 0.003, 0.004], 4), -0.0110, 0.0110, "sn_steel")
    carve(rl, [obox("Cut", (0, 0.0600, -0.142 + 0.0125 * k), (0.03, 0.0032, 0.0026), "sn_steel") for k in range(14)])
    keep(rl, bevel=0.0009, seg=2, fine=0.012, edge=0.3)
    prof = [(-0.2530, 0.0), (-0.2430, 0.0), (-0.2430, 0.0318), (-0.2525, 0.0322), (-0.2540, 0.0330), (-0.2540, 0.0345), (-0.2525, 0.0357), (-0.2300, 0.0360), (-0.2280, 0.0352), (-0.2260, 0.0360), (-0.2180, 0.0360), (-0.2080, 0.0350), (-0.1880, 0.0300), (-0.1700, 0.0242), (-0.1600, 0.0214), (-0.1500, 0.0206),
            (0.0250, 0.0206), (0.0310, 0.0214), (0.0370, 0.0236), (0.0400, 0.0240), (0.0405, 0.0262), (0.0420, 0.0270), (0.0540, 0.0270), (0.0555, 0.0262), (0.0560, 0.0250), (0.0640, 0.0268), (0.0800, 0.0290), (0.0840, 0.0290), (0.0840, 0.0)]
    keep(turned(prof[1:], (0, SY, 0), "sn_scope", sides=56, mods=lambda i, k: (0.0005 if i % 2 else -0.0005) if k + 1 in (21, 22) else 0.0), fine=0.013, edge=0.45)
    for (z, r, s) in ((-0.2445, 0.0322, -1), (0.0890, 0.0245, 1)):       # domed glass
        keep(turned([(z - s * 0.006, 0.0), (z - s * 0.006, r), (z, r), (z + s * 0.0012, r * 0.75), (z + s * 0.0020, r * 0.45), (z + s * 0.0023, 0.0)], (0, SY, 0), "sn_lens", sides=40), fine=0.006)
    keep(turned([(0.0780, 0.0230), (0.0780, 0.0296), (0.0800, 0.0310), (0.0850, 0.0312), (0.0862, 0.0302), (0.0876, 0.0312), (0.0935, 0.0316), (0.0965, 0.0312), (0.0980, 0.0298), (0.0980, 0.0272), (0.0965, 0.0254), (0.0880, 0.0240), (0.0780, 0.0230)], (0, SY, 0), "sg_rubber", sides=40), fine=0.010)
    for z in (-0.120, 0.008):
        keep(end_plate(round_hull([(0, SY, 0.0262), (0.0085, 0.0610, 0.0070), (-0.0085, 0.0610, 0.0070)], 44), z - 0.0090, z + 0.0090, "sn_steel", holes=[circle((0, SY), 0.0200, 32)]), bevel=0.0016, seg=3, fine=0.008, edge=0.4)
        for s in (-1, 1):
            keep(obox("Lug", (s * 0.0255, SY, z), (0.0042, 0.0062, 0.0078), "sn_steel"), bevel=0.0014, seg=3, fine=0.006, edge=0.4)     # the split's bolted lugs
            for d in (-0.0038, 0.0038):
                keep(turned([(SY + 0.0050, 0.0), (SY + 0.0050, 0.0024), (SY + 0.0074, 0.0024), (SY + 0.0080, 0.0018), (SY + 0.0080, 0.0)], (s * 0.0268, 0, z + d), "sg_scuff", "y", sides=14), fine=0.01)
        keep(turned([(0.0085, 0.0), (0.0085, 0.0066), (0.0185, 0.0066), (0.0195, 0.0056), (0.0195, 0.0)], (0, 0.0535, z), "sg_scuff", "x", sides=6), bevel=0.0007, seg=2, fine=0.008)   # clamp nut on the rail
    keep(turned(lip(-0.0905, -0.0495, 0.0245, 0.0035), (0, SY, 0), "sn_scope", sides=40), fine=0.008)
    knurl = lambda i, k: (0.0006 if i % 2 else -0.0006) if k in (5, 6) else 0.0
    tur = [(0.015, 0.0), (0.015, 0.0125), (0.0275, 0.0125), (0.0280, 0.0140), (0.0292, 0.0146), (0.0300, 0.0146), (0.0385, 0.0146), (0.0392, 0.0142), (0.0405, 0.0128), (0.0405, 0.0)]
    keep(turned([(SY + h, r) for (h, r) in tur], (0, 0, -0.070), "sn_scope_lt", "y", sides=48, mods=knurl), fine=0.010)
    keep(turned([(h - 0.001, r * 0.92) for (h, r) in tur], (0, SY, -0.070), "sn_scope_lt", "x", sides=48, mods=knurl), fine=0.010)
    keep(turned([(-h + 0.003, r * 1.02) for (h, r) in tur], (0, SY, -0.070), "sn_scope_lt", "x", sides=48, mods=knurl), fine=0.010)
    keep(turned([(SY + 0.0400, 0.0), (SY + 0.0400, 0.0046), (SY + 0.0412, 0.0046), (SY + 0.0412, 0.0)], (0, 0, -0.070), "sg_safety", "y", sides=20), bevel=0.0004, seg=2, fine=0.006)
    # duct tape over a crack in the tube
    for (z0, z1, g, t) in ((-0.043, -0.025, 0.0009, 0.10), (-0.036, -0.016, 0.0017, -0.08)):
        ring = circle((0, SY), 0.0206 + g, 40)
        rows = [(z0, -g - 0.001), (z0, -0.0003), (z0 + 0.0006, 0.0)] + [(z0 + (z1 - z0) * f, 0.0) for f in (0.25, 0.5, 0.75)] + [(z1 - 0.0006, 0.0), (z1, -0.0003), (z1, -g - 0.001)]
        keep(loft_rings("Tape", [[(x * (1 + d / 0.021), SY + (y - SY) * (1 + d / 0.021), z + t * (y - SY) + 0.0007 * noise.noise(Vector((x * 90, y * 90, z0 * 60)))) for (x, y) in ring] for (z, d) in rows], "sg_tape", sharp=180), fine=0.010)

    # ---- magazine, trigger and guard
    mag = side_plate(fillet([(-0.0760, -0.036), (-0.0060, -0.036), (-0.0040, -0.0800), (-0.0740, -0.0845)], [0, 0, 0.004, 0.005], 4), -0.0155, 0.0155, "sn_steel")
    carve(mag, [side_plate(fillet([(-0.066 + 0.020 * k, -0.0535), (-0.058 + 0.020 * k, -0.0535), (-0.0565 + 0.020 * k, -0.0745), (-0.0645 + 0.020 * k, -0.0745)], 0.0030, 4), min(s * 0.0143, s * 0.03), max(s * 0.0143, s * 0.03), "sn_steel") for s in (-1, 1) for k in range(3)])
    keep(mag, bevel=0.0016, seg=2, fine=0.010, edge=0.6)
    keep(side_plate(fillet([(-0.0785, -0.0815), (-0.0005, -0.0765), (0.0000, -0.0845), (-0.0780, -0.0895)], [0.002, 0.002, 0.003, 0.003], 4), -0.0178, 0.0178, "sg_rubber"), bevel=0.0020, seg=3, fine=0.008)
    guard = fillet([(-0.0030, -0.0400), (0.0780, -0.0400), (0.0780, -0.0660), (0.0660, -0.0775), (0.0120, -0.0775), (-0.0030, -0.0610)], [0, 0, 0, 0.012, 0.024, 0.020], 8)
    hole = fillet([(0.0025, -0.0455), (0.0610, -0.0455), (0.0610, -0.0650), (0.0570, -0.0727), (0.0145, -0.0727), (0.0025, -0.0595)], [0.005, 0.005, 0.009, 0.009, 0.020, 0.016], 8)
    keep(side_plate(guard, -0.0056, 0.0056, "sn_steel", holes=[hole]), bevel=0.0011, seg=2, fine=0.007, edge=0.5)
    keep(rod([(0, -0.0400, 0.030), (0, -0.0490, 0.0320), (0, -0.0560, 0.0315), (0, -0.0625, 0.0285), (0, -0.0670, 0.0245)], [(0.0040, 0.0044), (0.0040, 0.0040), (0.0040, 0.0033), (0.0038, 0.0028), (0.0034, 0.0022)], "sg_bare"), fine=0.02)

    # ---- bipod folded back under the front, strapped to it
    keep(side_plate(fillet([(-0.4440, -0.036), (-0.3960, -0.036), (-0.4000, -0.0655), (-0.4360, -0.0655)], [0, 0, 0.007, 0.010], 5), -0.0095, 0.0095, "sn_steel"), bevel=0.0016, seg=3, fine=0.008)
    keep(turned([(-0.0235, 0.0), (-0.0235, 0.0040), (-0.0225, 0.0052), (0.0225, 0.0052), (0.0235, 0.0040), (0.0235, 0.0)], (0, -0.0585, -0.418), "sg_scuff", "x", sides=20), fine=0.007)
    for s in (-1, 1):
        leg = [(-0.4270, 0.0), (-0.4270, 0.0052), (-0.4250, 0.0070), (-0.4110, 0.0070), (-0.4090, 0.0062), (-0.3250, 0.0062), (-0.3235, 0.0078), (-0.3215, 0.0082), (-0.3120, 0.0082), (-0.3100, 0.0078), (-0.3090, 0.0046), (-0.2400, 0.0046), (-0.2400, 0.0)]
        keep(turned(leg, (s * 0.0150, -0.0585, 0), "sn_barrel", sides=20), fine=0.012)
        foot = [(-0.2500, 0.0), (-0.2500, 0.0062), (-0.2480, 0.0075), (-0.2420, 0.0078), (-0.2360, 0.0092), (-0.2310, 0.0092), (-0.2285, 0.0078), (-0.2280, 0.0)]
        keep(turned(foot, (s * 0.0150, -0.0585, 0), "sg_rubber", sides=20), fine=0.01)
        _pin(s * 0.0202, -0.0585, -0.418, 0.0062, slot=s * 35)
    # the strap: round the stock, the barrel and both legs
    band = [(0.0225, 0.0035, 0.0105), (-0.0225, 0.0035, 0.0105), (0.0150, -0.031, 0.0180), (-0.0150, -0.031, 0.0180), (0.0150, -0.0585, 0.0050), (-0.0150, -0.0585, 0.0050), (0, BB, 0.0182)]
    rows = [(-0.290, -0.0022), (-0.290, -0.0004), (-0.2893, 0.0)] + [(-0.2893 + 0.0236 * f, 0.0) for f in (0.25, 0.5, 0.75)] + [(-0.2657, 0.0), (-0.265, -0.0004), (-0.265, -0.0022)]
    keep(loft_rings("Strap", [[(x, y, z) for (x, y) in round_hull([(a, b, r + 0.0016 + d) for (a, b, r) in band], 56)] for (z, d) in rows], "sn_strap", sharp=180), fine=0.010)
    keep(side_plate(rrect(-0.2935, -0.2615, -0.0330, -0.0130, 0.004), -0.0375, -0.0335, "sg_scuff", holes=[rrect(-0.2875, -0.2675, -0.0285, -0.0245, 0.0015, n=3), rrect(-0.2875, -0.2675, -0.0215, -0.0175, 0.0015, n=3)]), bevel=0.0010, seg=2, fine=0.007)

    # ---- butt: foam cheek rest taped on, spare rounds on a leather cuff, rubber pad
    foam = [(0.2200, 0.0150, 0.0180, 0.0460, 0.011, 0.004), (0.2300, 0.0185, 0.0200, 0.0525, 0.013, 0.004), (0.3080, 0.0195, 0.0220, 0.0535, 0.013, 0.004), (0.3180, 0.0165, 0.0220, 0.0480, 0.011, 0.004)]
    keep(skin(foam, "sn_foam", step=0.008, ends=0.005), fine=0.009)
    def belt(z, g):                # the tape's line round butt, thumbhole rail and foam at z
        hw, y0, y1, rt, rb = sect(main, z)
        f, rl0 = sect(foam, min(max(z, foam[1][0]), foam[2][0])), sect(rail, min(z, rail[-1][0]))
        c = [(s * (hw - rb), y0 + rb, rb) for s in (-1, 1)] + [(s * (hw - rt), y1 - rt, rt) for s in (-1, 1)] + [(s * (f[0] - f[3]), f[2] - f[3], f[3]) for s in (-1, 1)]
        if z < rail[-1][0] + 0.004:
            c += [(s * (rl0[0] - rl0[4]), rl0[1] + rl0[4], rl0[4]) for s in (-1, 1)]
        return round_hull([(x, y, r + 0.0006 + g) for (x, y, r) in c], 56)
    for (z0, z1, sl, g) in ((0.2270, 0.2465, 0.03, 0.0010), (0.2965, 0.3165, -0.03, 0.0010)):
        rows = [(z0, -0.0035), (z0, -0.0003), (z0 + 0.0006, 0.0)] + [(z0 + (z1 - z0) * f, 0.0) for f in (0.25, 0.5, 0.75)] + [(z1 - 0.0006, 0.0), (z1, -0.0003), (z1, -0.0035)]
        keep(loft_rings("Tape", [[(x, y, z + sl * (y + 0.03) + 0.0007 * noise.noise(Vector((x * 90, y * 90, z0 * 50)))) for (x, y) in belt(z, g + d)] for (z, d) in rows], "sg_tape", sharp=180), fine=0.013)
    keep(side_plate(rrect(0.2500, 0.2925, -0.0560, -0.0080, 0.006), -0.0300, -0.0240, "sg_leather"), bevel=0.0016, seg=3, fine=0.007)
    zs = [0.2850, 0.2715, 0.2580]
    outer = [(zs[-1] - 0.0090, -0.0285)]
    for z in reversed(zs):
        outer += [(z + 0.0080 * math.sin(math.radians(a)), -0.0354 - 0.0080 * math.cos(math.radians(a))) for a in range(-80, 81, 20)]
    outer += [(zs[0] + 0.0090, -0.0285)]
    keep(top_plate(outer, -0.0400, -0.0260, "sg_cloth"), bevel=0.0008, seg=2, fine=0.006, deg=42)
    for k, z in enumerate(zs):
        _cartridge((-0.0354, -0.0300 + (0.0014, -0.0010, 0.0006)[k], z), "y", False, "Body", 0.92)
    keep(skin(main[:-1] + [(0.3360, 0.0275, -0.0920, 0.0340, 0.016, 0.018), (0.3400, 0.0275, -0.0920, 0.0340, 0.016, 0.018)], "sg_white", step=0.004, ends=0.0006, z0=0.3345, z1=0.3380, grow=lambda z: 0.0008), fine=0.012)
    pad = skin([(0.3372, 0.0282, -0.0930, 0.0348, 0.017, 0.019), (0.3440, 0.0286, -0.0935, 0.0352, 0.017, 0.019), (0.3560, 0.0280, -0.0925, 0.0340, 0.017, 0.019)], "sg_rubber", step=0.006, ends=(0.0012, 0.005))
    keep(carve(pad, [side_plate(rrect(0.3415, 0.3495, -0.0770 + 0.0200 * k, -0.0660 + 0.0200 * k, 0.0036), -0.05, 0.05, "sg_rubber") for k in range(5)]), bevel=0.0009, seg=2, fine=0.016, deg=40)

    # ---- bolt: fluted body, shroud and a swept handle with a ball knob (lifts and cycles)
    bolt = [(0.0300, 0.0), (0.0300, 0.0098), (0.0312, 0.0110), (0.0330, 0.0112), (0.0345, 0.0104), (0.0365, 0.0119), (0.0480, 0.0120), (0.0900, 0.0120), (0.0960, 0.0118), (0.0972, 0.0108), (0.0985, 0.0116), (0.1040, 0.0116), (0.1062, 0.0104), (0.1070, 0.0080), (0.1070, 0.0)]
    keep(turned(bolt, (0, CY, 0), "sg_bolt", sides=36), p="Bolt", fine=0.008)
    # (slim at the root: it has to fit the housing's slots, which weapon_model_check measures)
    keep(rod([(0.004, CY - 0.0011, 0.080), (0.015, CY - 0.0042, 0.080), (0.0225, CY - 0.0063, 0.080), (0.030, CY - 0.0088, 0.0801), (0.045, CY - 0.0145, 0.0805), (0.056, CY - 0.0188, 0.0811), (0.063, CY - 0.0215, 0.0815)],
             [(0.0031, 0.0040), (0.0031, 0.0042), (0.0043, 0.0050), (0.0054, 0.0054), (0.0048, 0.0048), (0.0045, 0.0045), (0.0050, 0.0050)], "sg_bolt", sides=16), p="Bolt", fine=0.02)
    kn = [(0.0130 * -math.cos(math.pi * k / 12), 0.0130 * math.sin(math.pi * k / 12)) for k in range(13)]
    keep(turned([(0.0660 + h, max(r, 0.0)) for (h, r) in kn], (0, CY - 0.0222, 0.0815), "sg_rubber", "x", sides=24), p="Bolt", fine=0.008)
    # ---- the round a reload pushes into the port (hidden at rest)
    _cartridge((0.0, CY, 0.0), "z", False, "Round")
    sights((0.0, SY, 0.098), (0.0, SY, -0.253))
    empty("ScopeLens", (0.0, SY, 0.1))
    muzzle(-0.905, BB)
    return {"Bolt": (0.0, CY, 0.06), "Round": (0.0, CY, 0.0)}
