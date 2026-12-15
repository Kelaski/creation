# The sniper (keter, 2026-12-14: shape B, pipe frame). A long-range bolt gun welded together from scrap:
# a short steel frame in hand-sprayed green camo, a bent-pipe stock with a taped foam cheek rest, a
# slotted tube round a fluted barrel, a wide two-chamber brake you can look into, a big turned scope on
# a slotted rail, a folded bipod strapped under the tube and spare rounds on a leather patch.
# References: creation-reference weapons/sniper (several real rifles; none is copied).
# What the game relies on stays put: the muzzle, the scope line, the bolt housing with its port and
# slots (weapon_model_check knows their angles), the bolt's and the round's pivots, the grip.
COLORS.update({
    "sn_green": (0.135, 0.36, 0.135), "sn_green_lt": (0.25, 0.50, 0.20), "sn_green_dk": (0.045, 0.145, 0.06), "sn_camo": (0.34, 0.31, 0.13),
    "sn_tube": (0.135, 0.36, 0.135), "sn_weld": (0.30, 0.29, 0.28), "sn_pocket": (0.03, 0.045, 0.03),
    "sn_steel": (0.150, 0.158, 0.176), "sn_house": (0.25, 0.26, 0.275), "sn_barrel": (0.088, 0.092, 0.104), "sn_scope": (0.060, 0.062, 0.070),
    "sn_scope_lt": (0.15, 0.155, 0.17), "sn_lens": (0.10, 0.30, 0.46), "sn_lens_lt": (0.42, 0.70, 0.86),
    "sn_foam": (0.085, 0.083, 0.08), "sn_foam_lt": (0.17, 0.165, 0.155), "sn_cord": (0.40, 0.31, 0.17), "sn_cord_dk": (0.20, 0.145, 0.075),
    "sn_strap": (0.13, 0.125, 0.085), "sn_strap_lt": (0.24, 0.225, 0.15), "sn_copper": (0.62, 0.29, 0.13),
})
METAL |= {"sn_steel", "sn_house", "sn_barrel", "sn_scope", "sn_scope_lt", "sn_lens", "sn_lens_lt", "sn_copper", "sn_weld"}


def _rub_sn(p):
    """Where hands, a shoulder and window sills have rubbed the paint off."""
    s = 0.0
    for (c, rad, w) in (((0.031, -0.004, 0.085), 0.034, 0.40), ((0, -0.046, -0.095), 0.040, 0.40), ((0, -0.046, 0.005), 0.035, 0.34), ((-0.031, -0.015, -0.150), 0.045, 0.34),
                        ((0.030, -0.030, -0.186), 0.035, 0.40), ((0, -0.112, 0.105), 0.030, 0.40), ((0, 0.0, 0.206), 0.030, 0.40), ((0, 0.0, 0.326), 0.030, 0.40)):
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
        ("sg_scuff", lambda q: _off_sn(q) - 0.69),
        ("sg_rust", lambda q: _off_sn(q) + 0.35 * grain(q.p, 120, 9, 14) - 1.0),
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
    keep(turned([(at(h), r * s) for (h, r) in case], c, "sg_brass", axis, sides=13 if LITE else 20), p=p, fine=0.012)
    tip = [(0.0270, 0.0), (0.0270, 0.0039), (0.0340, 0.0039), (0.0400, 0.0034), (0.0450, 0.0025), (0.0485, 0.0014), (0.0500, 0.0006), (0.0502, 0.0)]
    keep(turned([(at(h), r * s) for (h, r) in tip], c, "sn_copper", axis, sides=18), p=p, fine=0.012)
# the tube: thin wall and many slots, so corners alone would strip it bare; it wears where a hand holds it
WEAR["sn_tube"] = WEAR["sn_green"][:3] + [
    ("sn_green_dk", lambda q: 0.9 * grain(q.p, 44, 21.0, 18) + 0.25 * q.edge + 0.5 * near(q.p, HELD_SN, 0.05) - 0.56),
    ("sg_scuff", lambda q: 0.9 * grain(q.p, 44, 21.0, 18) + 0.25 * q.edge + 0.5 * near(q.p, HELD_SN, 0.05) - 0.64)]
WEAR["sn_weld"] = [("sg_rust", lambda q: 0.9 * grain(q.p, 60, 4, 50) - 0.30)]
HELD_SN = [(0.030, -0.005, -0.30), (-0.030, 0.0, -0.27), (0.0, -0.020, -0.33), (0.0, 0.0445, -0.44)]


def _weld(c, r, z, w=0.0042, tilt=0.0):
    """A lumpy weld bead round a pipe of radius r, centered at (c, z) along z."""
    prof = [(z - w, r - 0.0015), (z - w * 0.9, r + 0.0006), (z - w * 0.4, r + 0.0026), (z + w * 0.4, r + 0.0026), (z + w * 0.9, r + 0.0006), (z + w, r - 0.0015)]
    keep(turned(prof, (c[0], c[1], 0), "sn_weld", sides=44, mods=lambda i, k: 0.0007 * math.sin(i * 2 * math.pi / 4) if k in (2, 3) else 0.0), fine=0.009, own=True)



PART_INFO["sniper"] = {
    "Bolt": ((0.0, 0.030, 0.06), "turns up 65 degrees about the barrel's line, then slides back 8 cm", True),
    "Round": ((0.0, 0.030, 0.0), "the round a reload pushes into the port; hidden at rest", True),
    "Mag": ((0.0, -0.0262, -0.0460), "drops straight down out of its well", True),
    "Trigger": ((0.0, -0.0400, 0.0300), "tips back about 12 degrees about its top", False),
    "BipodLegL": ((-0.0230, -0.0370, -0.4320), "swings forward and down about the axle, once the strap is off", False),
    "BipodLegR": ((0.0230, -0.0370, -0.4320), "swings forward and down about the axle, once the strap is off", False),
    "BipodStrap": ((0.0, 0.0120, -0.2770), "holds the folded legs; hide it when they swing out", False),
    "ScopeDialTop": ((0.0, 0.0850, -0.0700), "turns about its upright axis", False),
    "SpareRound1": ((-0.0295, 0.0034, 0.2810), "lifts up out of its loop", False),
    "SpareRound2": ((-0.0295, 0.0010, 0.2675), "lifts up out of its loop", False),
    "SpareRound3": ((-0.0295, 0.0026, 0.2540), "lifts up out of its loop", False),
    "Fixed_Frame": (None, "the painted steel frame with the trigger guard", False),
    "Fixed_Grip": (None, "the cord-wrapped grip", False),
    "Fixed_Handguard": (None, "the slotted tube round the barrel with its collars and the bipod's mount", False),
    "Fixed_Receiver": (None, "the receiver and the bolt's housing with the port", False),
    "Fixed_Barrel": (None, "the barrel and its two-chamber brake", False),
    "Fixed_Scope": (None, "the scope, its rings and the rail", False),
    "Fixed_Stock": (None, "pipes, cheek rest, shoulder plate, rubber pad and the spare rounds' loops", False),
}


def sniper():
    CY, BB, SY = 0.030, 0.012, 0.085              # the bolt's, the barrel's and the scope's height
    # ---- stock: a short painted steel frame under the receiver, pipe rear, slotted tube front
    section("Fixed_Frame")
    main = [(-0.186, 0.0300, -0.046, 0.004, 0.008, 0.010), (-0.090, 0.0310, -0.046, 0.008, 0.008, 0.010), (0.100, 0.0300, -0.044, 0.008, 0.008, 0.010), (0.150, 0.0250, -0.042, 0.006, 0.010, 0.012), (0.176, 0.0200, -0.038, 0.002, 0.010, 0.012)]
    G0, G1 = Vector((0, -0.028, 0.083)), Vector((0, -0.1165, 0.112))
    ax = (G1 - G0).normalized()
    fw = Vector((0, ax.z, -ax.y))

    def grip_at(x, y, t):
        q = G0 + ax * t + fw * y
        return (x, q.y, q.z)
    ln = (G1 - G0).length
    gst = [(0.0, 0.0200, -0.0215, 0.028, 0.013, 0.012), (0.030, 0.0180, -0.0185, 0.0200, 0.013, 0.012), (0.060, 0.0185, -0.0210, 0.0195, 0.013, 0.012), (ln, 0.0200, -0.0215, 0.0235, 0.013, 0.012)]
    frame = skin(main, "sn_green", step=0.007, ends=(0.004, 0.004))
    cuts = [side_plate(rrect(z - 0.013, z + 0.013, -0.0300, -0.0170, 0.0060, n=2 if LITE else 4), min(s * 0.0274, s * 0.05), max(s * 0.0274, s * 0.05), "sn_pocket") for s in (-1, 1) for z in (-0.150, -0.085, -0.045)]
    cuts.append(top_plate(rrect(-0.0875, -0.0040, -0.0196, 0.0196, 0.003, n=3), -0.07, -0.0240, "sn_pocket"))     # the magazine's well
    keep(carve(frame, cuts), bevel=0.0012, seg=1 if LITE else 2, deg=50, fine=0.014)     # pressed pockets stiffen the sheet steel
    section("Fixed_Grip")
    keep(skin(gst, "sn_green", step=0.006, ends=(0.002, 0.005), frame=lambda x, y, z: grip_at(x, y, z)), fine=0.012)
    keep(skin(gst, "sn_cord", step=0.0014, ends=0.0010, z0=0.034, z1=ln - 0.012, frame=lambda x, y, z: grip_at(x, y, z + 0.10 * y),
              grow=lambda z: 0.0004 + 0.0018 * abs(math.sin(math.pi * z / 0.0056)) ** 0.6), fine=0.012)
    section("Fixed_Handguard")
    R = 0.0325
    hg = ring([(-0.470, 0.0262), (-0.470, R - 0.001), (-0.4685, R), (-0.182, R), (-0.1805, R - 0.001), (-0.1805, 0.0262), (-0.470, 0.0262)], (0, BB, 0), "sn_tube", sides=36 if LITE else 56)
    cuts = []
    for k in range(5):
        z = -0.428 + 0.052 * k
        for ang in (0, 60, 120, 180, 240, 300):
            c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            o = side_plate(rrect(z - 0.019, z + 0.019, -0.0062, 0.0062, 0.0060, n=2 if LITE else 3), 0.020, 0.05, "sn_pocket")
            for v in o.data.vertices:
                x, d = v.co.x, v.co.z
                v.co.x, v.co.z = x * c - d * s, x * s + d * c + BB
            cuts.append(o)
    keep(carve(hg, cuts), bevel=0.0010, seg=1, deg=50, fine=0.034)
    for z in (-0.4625, -0.1965):
        wall = [(z - 0.0085, R - 0.0010)] + lip(z - 0.0085, z + 0.0085, R + 0.0030, 0.002) + [(z + 0.0085, R - 0.0010), (z - 0.0085, R - 0.0010)]
        keep(ring(wall, (0, BB, 0), "sn_steel", sides=48), fine=0.014)
        for s in (-1, 1):      # the screws that hold the tube on
            keep(turned([(R + 0.0010, 0.0), (R + 0.0010, 0.0042), (R + 0.0044, 0.0042), (R + 0.0052, 0.0034), (R + 0.0052, 0.0)], (0, BB, z), "sg_scuff", "x", sides=18, mods=None) if s > 0 else
                 turned([(-R - 0.0010, 0.0), (-R - 0.0010, 0.0042), (-R - 0.0044, 0.0042), (-R - 0.0052, 0.0034), (-R - 0.0052, 0.0)], (0, BB, z), "sg_scuff", "x", sides=18), fine=0.006)

    # ---- receiver: one steel body bedded in the stock, cut away round the bolt's port and handle
    section("Fixed_Receiver")
    rec = [(-0.176, 0.0235, -0.022, 0.0340, 0.014, 0.008), (-0.158, 0.0265, -0.022, 0.0400, 0.014, 0.008), (0.100, 0.0265, -0.022, 0.0400, 0.014, 0.008), (0.134, 0.0250, -0.022, 0.0360, 0.014, 0.008)]
    body = skin(rec, "sn_steel", step=0.014, ends=(0.004, 0.004), n=7)
    cut = [side_plate(fillet([(0.0275, 0.0115), (0.16, 0.0115), (0.16, 0.07), (0.0275, 0.07)], [0.004, 0, 0, 0], 4), -0.0158, 0.06, "sn_steel"),
           side_plate(fillet([(-0.150, 0.0225), (-0.030, 0.0225), (-0.030, 0.0250), (-0.150, 0.0250)], 0.0011, 3), 0.0258, 0.04, "sg_dark"),
           side_plate(fillet([(-0.150, 0.0225), (0.112, 0.0225), (0.112, 0.0250), (-0.150, 0.0250)], 0.0011, 3), -0.04, -0.0258, "sg_dark")]
    keep(carve(body, cut), bevel=0.0012, seg=2, fine=0.016, deg=38)
    # bolt housing: a tube with the port, the handle's slot and the slot it slides back along
    house = turned([(-0.135, 0.0), (-0.135, 0.0195), (-0.1325, 0.0215), (-0.130, 0.0220), (0.1875, 0.0220), (0.1893, 0.0214), (0.190, 0.0200), (0.190, 0.0)], (0, CY, 0), "sn_house", sides=48)
    keep(carve(house, [tube("Cut", (0, CY, 0.03), (0, CY, 0.2), 0.013, "sg_dark", sides=32), sector(0.0, CY, 0.03, 0.11, 20.0, 110.0, 0.03, "sn_house"),
                       sector(0.0, CY, 0.071, 0.089, -33.0, 21.0, 0.03, "sn_house"), sector(0.0, CY, 0.109, 0.2, 30.0, 66.0, 0.03, "sn_house")]), bevel=0.0007, seg=1, fine=0.013, deg=38)
    for (y, z, a) in ((0.002, -0.125, 20), (0.002, 0.012, -40)):
        for s in (-1, 1):
            _pin(s * 0.0330, y - 0.006, z, 0.0056, slot=a * s)

    # ---- barrel: heavy, fluted, with a big two-chamber brake open to both sides
    section("Fixed_Barrel")
    fl = [(-0.14, 0.0), (-0.14, 0.0205), (-0.200, 0.0200), (-0.480, 0.0196), (-0.500, 0.0195), (-0.520, 0.0194), (-0.60, 0.0192), (-0.69, 0.0190), (-0.748, 0.0188), (-0.764, 0.0187), (-0.780, 0.0187), (-0.8120, 0.0186), (-0.8120, 0.0096), (-0.7000, 0.0096), (-0.7000, 0.0)]
    dip = {5: 0.0036, 6: 0.0038, 7: 0.0038, 8: 0.0036, 4: 0.0014, 9: 0.0014}
    keep(turned(fl, (0, BB, 0), "sn_barrel", sides=48, mods=lambda i, k: -dip.get(k, 0.0) * max(0.0, math.cos(6 * 2 * math.pi * (i + 0.5) / 48)) ** 0.7), fine=0.020)
    for k in range(4):
        z = -0.744 - 0.0090 * k
        keep(ring([(z, 0.0165), (z, 0.0192), (z - 0.0005, 0.0196), (z - 0.0042, 0.0196), (z - 0.0047, 0.0192), (z - 0.0047, 0.0165), (z, 0.0165)], (0, BB, 0), "sg_white", sides=40), fine=0.02)
    pl = fillet([(-0.0205, -0.796), (-0.0440, -0.818), (-0.0440, -0.872), (-0.0250, -0.905), (0.0250, -0.905), (0.0440, -0.872), (0.0440, -0.818), (0.0205, -0.796)], [0.004, 0.006, 0.008, 0.005, 0.005, 0.008, 0.006, 0.004], 5)
    pl = [(z, x) for (x, z) in pl]
    HOLLOWS.append((0.0, BB, 0.0100, -0.9050, -0.70))
    br = top_plate(pl, BB - 0.0235, BB + 0.0235, "sn_steel")
    cuts = [tube("Cut", (0, BB, -0.70), (0, BB, -0.95), 0.0100, "sg_dark", sides=32)]
    for s in (-1, 1):
        for (z0, z1) in ((-0.8440, -0.8180), (-0.8800, -0.8540)):
            cuts.append(side_plate(fillet([(z0 - 0.003, BB - 0.0165), (z1 - 0.003, BB - 0.0165), (z1 + 0.003, BB + 0.0165), (z0 + 0.003, BB + 0.0165)], 0.004, 4), min(s * 0.0125, s * 0.07), max(s * 0.0125, s * 0.07), "sg_dark"))
    cuts.append(turned([(-0.9060, 0.0), (-0.9060, 0.0150), (-0.9030, 0.0128), (-0.9005, 0.0100), (-0.8990, 0.0)], (0, BB, 0), "sg_dark", sides=32))     # the bore's dished mouth
    for s in (-1, 1):           # top and bottom slope down to the front and to the neck
        cuts.append(side_plate([(-0.9300, BB + s * 0.0100), (-0.8820, BB + s * 0.0245), (-0.8820, BB + s * 0.0400), (-0.9300, BB + s * 0.0400)], -0.06, 0.06, "sn_steel"))
        cuts.append(side_plate([(-0.7800, BB + s * 0.0150), (-0.8120, BB + s * 0.0245), (-0.8120, BB + s * 0.0400), (-0.7800, BB + s * 0.0400)], -0.06, 0.06, "sn_steel"))
    cuts += [obox("Cut", (0, BB + 0.0245, z), (0.0290, 0.0042, 0.0024), "sg_dark") for z in (-0.8330, -0.8430, -0.8530)]     # grooves across the top
    keep(carve(br, cuts), bevel=0.0016, seg=3, fine=0.010, deg=38, edge=0.7)

    # ---- scope: rail, two split rings, tube with bells and hood, glass set back, three turrets
    section("Fixed_Scope")
    rl = side_plate(fillet([(-0.152, 0.045), (0.0265, 0.045), (0.0265, 0.0590), (-0.152, 0.0590)], [0, 0, 0.003, 0.004], 4), -0.0110, 0.0110, "sn_steel")
    carve(rl, [obox("Cut", (0, 0.0600, -0.142 + 0.0125 * k), (0.03, 0.0032, 0.0026), "sn_steel") for k in range(14)])
    keep(rl, bevel=0.0009, seg=2, fine=0.012, edge=0.3)
    prof = [(-0.2530, 0.0), (-0.2430, 0.0), (-0.2430, 0.0318), (-0.2525, 0.0322), (-0.2540, 0.0330), (-0.2540, 0.0345), (-0.2525, 0.0357), (-0.2300, 0.0360), (-0.2280, 0.0352), (-0.2260, 0.0360), (-0.2180, 0.0360), (-0.2080, 0.0350), (-0.1880, 0.0300), (-0.1700, 0.0242), (-0.1600, 0.0214), (-0.1500, 0.0206),
            (0.0250, 0.0206), (0.0310, 0.0214), (0.0370, 0.0236), (0.0400, 0.0240), (0.0405, 0.0262), (0.0420, 0.0270), (0.0540, 0.0270), (0.0555, 0.0262), (0.0560, 0.0250), (0.0640, 0.0268), (0.0800, 0.0290), (0.0840, 0.0290), (0.0840, 0.0)]
    keep(turned(prof[1:], (0, SY, 0), "sn_scope", sides=52, mods=lambda i, k: (0.0005 if i % 2 else -0.0005) if k + 1 in (21, 22) else 0.0), fine=0.020, edge=0.45)
    for (z, r, s) in ((-0.2445, 0.0322, -1), (0.0890, 0.0245, 1)):       # domed glass
        keep(turned([(z - s * 0.006, 0.0), (z - s * 0.006, r), (z, r), (z + s * 0.0012, r * 0.75), (z + s * 0.0020, r * 0.45), (z + s * 0.0023, 0.0)], (0, SY, 0), "sn_lens", sides=40), fine=0.006)
    keep(turned([(0.0780, 0.0230), (0.0780, 0.0296), (0.0800, 0.0310), (0.0850, 0.0312), (0.0862, 0.0302), (0.0876, 0.0312), (0.0935, 0.0316), (0.0965, 0.0312), (0.0980, 0.0298), (0.0980, 0.0272), (0.0965, 0.0254), (0.0880, 0.0240), (0.0780, 0.0230)], (0, SY, 0), "sg_rubber", sides=28 if LITE else 40), fine=0.014)
    for z in (-0.120, 0.008):
        keep(end_plate(round_hull([(0, SY, 0.0262), (0.0085, 0.0610, 0.0070), (-0.0085, 0.0610, 0.0070)], 44), z - 0.0090, z + 0.0090, "sn_steel", holes=[circle((0, SY), 0.0200, 32)]), bevel=0.0016, seg=3, fine=0.008, edge=0.4)
        for s in (-1, 1):
            keep(obox("Lug", (s * 0.0255, SY, z), (0.0042, 0.0062, 0.0078), "sn_steel"), bevel=0.0014, seg=3, fine=0.006, edge=0.4)     # the split's bolted lugs
            for d in (-0.0038, 0.0038):
                keep(turned([(SY + 0.0050, 0.0), (SY + 0.0050, 0.0024), (SY + 0.0074, 0.0024), (SY + 0.0080, 0.0018), (SY + 0.0080, 0.0)], (s * 0.0268, 0, z + d), "sg_scuff", "y", sides=14), fine=0.01, own=True)
        keep(turned([(0.0085, 0.0), (0.0085, 0.0066), (0.0185, 0.0066), (0.0195, 0.0056), (0.0195, 0.0)], (0, 0.0535, z), "sg_scuff", "x", sides=6), bevel=0.0007, seg=2, fine=0.008)   # clamp nut on the rail
    keep(turned(lip(-0.0905, -0.0495, 0.0245, 0.0035), (0, SY, 0), "sn_scope", sides=40), fine=0.008)
    knurl = lambda i, k: (0.0006 if i % 2 else -0.0006) if k in (5, 6) else 0.0
    tur = [(0.015, 0.0), (0.015, 0.0125), (0.0275, 0.0125), (0.0280, 0.0140), (0.0292, 0.0146), (0.0300, 0.0146), (0.0385, 0.0146), (0.0392, 0.0142), (0.0405, 0.0128), (0.0405, 0.0)]
    keep(turned([(SY + h, r) for (h, r) in tur], (0, 0, -0.070), "sn_scope_lt", "y", sides=28 if LITE else 48, mods=knurl), p="ScopeDialTop", fine=0.010)
    keep(turned([(h - 0.001, r * 0.92) for (h, r) in tur], (0, SY, -0.070), "sn_scope_lt", "x", sides=28 if LITE else 48, mods=knurl), fine=0.010)
    keep(turned([(-h + 0.003, r * 1.02) for (h, r) in tur], (0, SY, -0.070), "sn_scope_lt", "x", sides=28 if LITE else 48, mods=knurl), fine=0.010)
    keep(turned([(SY + 0.0400, 0.0), (SY + 0.0400, 0.0046), (SY + 0.0412, 0.0046), (SY + 0.0412, 0.0)], (0, 0, -0.070), "sg_safety", "y", sides=20), p="ScopeDialTop", bevel=0.0004, seg=2, fine=0.006)
    # duct tape over a crack in the tube
    for (z0, z1, g, t) in ((-0.043, -0.025, 0.0009, 0.10), (-0.036, -0.016, 0.0017, -0.08)):
        hoop = circle((0, SY), 0.0206 + g, 40)
        rows = [(z0, -g - 0.001), (z0, -0.0003), (z0 + 0.0006, 0.0)] + [(z0 + (z1 - z0) * f, 0.0) for f in (0.25, 0.5, 0.75)] + [(z1 - 0.0006, 0.0), (z1, -0.0003), (z1, -g - 0.001)]
        keep(loft_rings("Tape", [[(x * (1 + d / 0.021), SY + (y - SY) * (1 + d / 0.021), z + t * (y - SY) + 0.0007 * noise.noise(Vector((x * 90, y * 90, z0 * 60)))) for (x, y) in hoop] for (z, d) in rows], "sg_tape", sharp=180), fine=0.010)

    # ---- magazine, trigger and guard
    mag = side_plate(fillet([(-0.0860, -0.0262), (-0.0060, -0.0262), (-0.0040, -0.1020), (-0.0840, -0.1090)], [0, 0, 0.005, 0.006], 4), -0.0185, 0.0185, "sn_steel")
    carve(mag, [side_plate(fillet([(-0.075 + 0.023 * k, -0.0560), (-0.064 + 0.023 * k, -0.0560), (-0.0625 + 0.023 * k, -0.0950), (-0.0735 + 0.023 * k, -0.0950)], 0.0036, 4), min(s * 0.0158, s * 0.03), max(s * 0.0158, s * 0.03), "sn_steel") for s in (-1, 1) for k in range(3)])
    keep(mag, p="Mag", bevel=0.0012, seg=2, fine=0.014, edge=0.6)
    keep(side_plate(fillet([(-0.0885, -0.1055), (-0.0015, -0.0980), (-0.0010, -0.1060), (-0.0880, -0.1140)], [0.002, 0.002, 0.003, 0.003], 4), -0.0208, 0.0208, "sg_rubber"), p="Mag", bevel=0.0020, seg=3, fine=0.008)
    section("Fixed_Frame")
    guard = fillet([(-0.0030, -0.0400), (0.0780, -0.0400), (0.0780, -0.0660), (0.0660, -0.0775), (0.0120, -0.0775), (-0.0030, -0.0610)], [0, 0, 0, 0.012, 0.024, 0.020], 8)
    hole = fillet([(0.0025, -0.0480), (0.0610, -0.0480), (0.0610, -0.0650), (0.0570, -0.0727), (0.0145, -0.0727), (0.0025, -0.0595)], [0.005, 0.005, 0.009, 0.009, 0.020, 0.016], 8)
    keep(side_plate(guard, -0.0056, 0.0056, "sn_steel", holes=[hole]), bevel=0.0011, seg=2, fine=0.007, edge=0.5)
    keep(rod([(0, -0.0400, 0.030), (0, -0.0490, 0.0320), (0, -0.0560, 0.0315), (0, -0.0625, 0.0285), (0, -0.0670, 0.0245)], [(0.0040, 0.0044), (0.0040, 0.0040), (0.0040, 0.0033), (0.0038, 0.0028), (0.0034, 0.0022)], "sg_bare"), p="Trigger", fine=0.02)

    # ---- bipod folded back, one leg on each side of the tube
    section("Fixed_Handguard")
    keep(side_plate(fillet([(-0.4600, -0.016), (-0.4080, -0.016), (-0.4120, -0.0450), (-0.4520, -0.0450)], [0, 0, 0.007, 0.010], 5), -0.0130, 0.0130, "sn_steel"), bevel=0.0016, seg=3, fine=0.008)
    keep(turned([(-0.0300, 0.0), (-0.0300, 0.0052), (0.0300, 0.0052), (0.0300, 0.0)], (0, -0.0370, -0.432), "sg_scuff", "x", sides=20), bevel=0.001, seg=2, fine=0.007)
    for s in (-1, 1):
        leg = "BipodLegL" if s < 0 else "BipodLegR"
        keep(turned([(-0.4400, 0.0), (-0.4400, 0.0060), (-0.4380, 0.0076), (-0.3300, 0.0076), (-0.3285, 0.0090), (-0.3160, 0.0090), (-0.3145, 0.0056), (-0.2300, 0.0056), (-0.2300, 0.0)], (s * 0.0230, -0.0370, 0), "sn_barrel", sides=20), p=leg, fine=0.012)
        keep(turned([(-0.2420, 0.0), (-0.2420, 0.0074), (-0.2380, 0.0092), (-0.2240, 0.0104), (-0.2190, 0.0100), (-0.2170, 0.0080), (-0.2170, 0.0)], (s * 0.0230, -0.0370, 0), "sg_rubber", sides=20), p=leg, fine=0.01)
    # the strap: round the tube and both legs
    band = [(0, BB, R), (0.0230, -0.0370, 0.0076), (-0.0230, -0.0370, 0.0076)]
    rows = [(-0.2890, -0.0022), (-0.2890, -0.0004), (-0.2883, 0.0)] + [(-0.2883 + 0.0216 * f, 0.0) for f in (0.25, 0.5, 0.75)] + [(-0.2667, 0.0), (-0.2660, -0.0004), (-0.2660, -0.0022)]
    keep(loft_rings("Strap", [[(x, y, z) for (x, y) in round_hull([(p, q, r + 0.0016 + d) for (p, q, r) in band], 64)] for (z, d) in rows], "sn_strap", sharp=180), p="BipodStrap", fine=0.014)

    # ---- butt: bent pipe, shoulder plate, taped foam cheek rest, thick rubber pad
    section("Fixed_Stock")
    keep(rod([(0, -0.020, 0.150), (0, -0.020, 0.200), (0, -0.018, 0.260), (0, -0.016, 0.338)], [(0.0150, 0.0150)] * 4, "sn_barrel", sides=28), fine=0.012)
    keep(rod([(0, -0.024, 0.196), (0, -0.044, 0.222), (0, -0.066, 0.268), (0, -0.076, 0.300), (0, -0.078, 0.338)], [(0.0090, 0.0090)] * 5, "sn_barrel", sides=22), fine=0.012)
    _weld((0, -0.0200), 0.0150, 0.1785)
    _weld((0, -0.0162), 0.0150, 0.3310)
    _weld((0, -0.0778), 0.0090, 0.3315, w=0.0036)
    comb = [(0.2040, 0.0130, -0.0180, 0.0200, 0.010, 0.010), (0.2140, 0.0180, -0.0200, 0.0260, 0.012, 0.012), (0.3160, 0.0185, -0.0200, 0.0270, 0.012, 0.012), (0.3260, 0.0140, -0.0180, 0.0220, 0.010, 0.010)]
    keep(skin(comb, "sn_green", step=0.007, ends=0.005), fine=0.010)
    foam = [(0.2090, 0.0160, 0.0140, 0.0430, 0.011, 0.005), (0.2190, 0.0205, 0.0120, 0.0510, 0.014, 0.005), (0.3110, 0.0210, 0.0120, 0.0520, 0.014, 0.005), (0.3210, 0.0170, 0.0140, 0.0450, 0.011, 0.005)]
    keep(skin(foam, "sn_foam", step=0.008, ends=0.005), fine=0.012)
    for (z0, z1) in ((0.2255, 0.2415), (0.2955, 0.3115)):
        line = lambda g: round_hull([(x, y, r + 0.0008 + g) for (x, y, r) in ((0.0070, 0.0376, 0.0145), (-0.0070, 0.0376, 0.0145), (0.0070, -0.0070, 0.0142), (-0.0070, -0.0070, 0.0142), (0, -0.0185, 0.0150))], 56)
        rows = [(z0, -0.0030), (z0, -0.0003), (z0 + 0.0006, 0.0), ((z0 + z1) / 2, 0.0), (z1 - 0.0006, 0.0), (z1, -0.0003), (z1, -0.0030)]
        keep(loft_rings("Tape", [[(x, y, z) for (x, y) in line(d)] for (z, d) in rows], "sg_tape", sharp=180), fine=0.013)
    keep(skin([(0.3330, 0.0240, -0.0930, 0.0340, 0.014, 0.016), (0.3400, 0.0240, -0.0930, 0.0340, 0.014, 0.016)], "sn_steel", step=0.004, ends=0.0015), fine=0.012)
    pad = skin([(0.3395, 0.0262, -0.0960, 0.0365, 0.016, 0.018), (0.3470, 0.0270, -0.0965, 0.0370, 0.016, 0.018), (0.3600, 0.0262, -0.0950, 0.0355, 0.016, 0.018)], "sg_rubber", step=0.008, ends=(0.0012, 0.005))
    keep(pad, fine=0.014)
    keep(side_plate(rrect(0.2450, 0.2900, -0.0170, 0.0090, 0.005), -0.0230, -0.0170, "sg_leather"), bevel=0.0014, seg=3, fine=0.007)
    zs = [0.2810, 0.2675, 0.2540]
    outer = [(zs[-1] - 0.0086, -0.0215)]
    for z in reversed(zs):
        outer += [(z + 0.0078 * math.sin(math.radians(t)), -0.0295 - 0.0078 * math.cos(math.radians(t))) for t in range(-80, 81, 20)]
    outer += [(zs[0] + 0.0086, -0.0215)]
    keep(top_plate(outer, -0.0120, 0.0020, "sg_cloth"), fine=0.006)
    for k, z in enumerate(zs):
        _cartridge((-0.0295, 0.0020 + (0.0014, -0.0010, 0.0006)[k], z), "y", False, "SpareRound%d" % (k + 1), 0.92)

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
    return pivots_of("sniper")
