# The shotgun, rebuilt to the photo statue's standard (keter, 2026-12-13). A worn pump gun: a humped
# steel receiver flowing into one carved, orange-painted stock with its grip, a trench-style
# perforated heat shield with the barrel really showing through, a corncob pump on two action bars,
# a leather saddle of spare shells on the left, duct tape and a hockey-taped grip.
# References: creation-reference weapons/shotgun (several real guns; none is copied).
# What the game relies on stays put: the muzzle, the sight line, the loading port, the pump's and the
# loading shell's pivots, the grip.
COLORS.update({
    "sg_steel": (0.150, 0.158, 0.176), "sg_barrel": (0.070, 0.073, 0.083), "sg_shield": (0.15, 0.15, 0.152),
    "sg_scuff": (0.28, 0.29, 0.31), "sg_bare": (0.52, 0.53, 0.54), "sg_rust": (0.33, 0.14, 0.055),
    "sg_rust_dk": (0.19, 0.075, 0.035), "sg_dark": (0.022, 0.022, 0.025), "sg_bolt": (0.45, 0.46, 0.47),
    "sg_paint": (0.83, 0.30, 0.035), "sg_paint_lt": (0.93, 0.44, 0.09), "sg_paint_dk": (0.56, 0.165, 0.02),
    "sg_wood": (0.43, 0.20, 0.07), "sg_wood_dk": (0.235, 0.10, 0.035),
    "sg_rubber": (0.035, 0.034, 0.036), "sg_rubber_lt": (0.10, 0.098, 0.095),
    "sg_tape": (0.50, 0.51, 0.49), "sg_tape_dk": (0.31, 0.31, 0.29), "sg_cloth": (0.05, 0.05, 0.052),
    "sg_cloth_lt": (0.13, 0.128, 0.12), "sg_leather": (0.17, 0.085, 0.04), "sg_leather_lt": (0.31, 0.18, 0.09),
    "sg_shell": (0.62, 0.065, 0.04), "sg_shell_dk": (0.36, 0.035, 0.025), "sg_brass": (0.74, 0.50, 0.15),
    "sg_brass_dk": (0.40, 0.25, 0.08), "sg_bead": (0.95, 0.72, 0.22), "sg_safety": (0.72, 0.07, 0.05),
    "sg_white": (0.80, 0.77, 0.68), "sg_yellow": (0.92, 0.66, 0.07),
})
METAL |= {"sg_steel", "sg_barrel", "sg_shield", "sg_scuff", "sg_bare", "sg_bolt", "sg_brass", "sg_bead", "sg_brass_dk"}


def _tally(p):
    """1 round the tally marks: their cut edges are scratches, not worn corners."""
    return 1.0 if p[0] > 0.027 and -0.032 < p[1] < 0.004 and 0.008 < p[2] < 0.050 else 0.0


PINS = [(0.0, 0.049, 0.0535)] + [(x, y, z) for (y, z) in ((-0.0435, -0.088), (-0.043, 0.056), (-0.013, 0.073)) for x in (-0.030, 0.030)]
# where a hand closes the bolt, shells go in, and the gun gets set down
HANDLED = [(0.030, 0.0185, -0.050), (0.030, 0.0185, -0.012), (0.030, 0.0185, -0.096), (0.0, -0.052, -0.072), (0.0, -0.052, 0.008), (0.0262, -0.030, -0.130), (-0.0262, -0.030, -0.130),
           (0.020, 0.047, 0.020), (-0.021, 0.046, -0.020), (0.006, 0.042, 0.088)]     # the top's shoulders, carried against a pack
JOINTS = (-0.1405, -0.170, -0.4715, -0.502)      # collar, shield bands, clamp: water sits there


def _steel(o, scuff=0.0, rust=0.0, chips=0.0):
    """Blued steel, worn where it gets used: rubbed pale on the corners and round the ports, bare on
    the sharpest edges, rust creeping out of the screws, joints and nooks. Flat sides stay whole."""
    def rubbed(q):
        return min(1.0, q.edge * 1.35 + 0.75 * near(q.p, HANDLED, 0.026))

    def wet(q):
        j = max(0.0, 1.0 - min(abs(q.p[2] - z) for z in JOINTS) / 0.016)
        return max(near(q.p, PINS, 0.017), 0.8 * j, 1.1 * min(q.nook, 0.7))
    return [
        ("sg_scuff", lambda q: rubbed(q) * (1.15 + scuff) + 0.30 * grain(q.p, 48, o, 24) - 0.60 - _tally(q.p)),
        ("sg_bare", lambda q: q.edge * 1.6 + 0.34 * grain(q.p, 80, o + 7, 44) - 1.02 + chips - _tally(q.p)),
        ("sg_rust", lambda q: wet(q) * 0.95 + 0.42 * grain(q.p, 42, o + 3, 30) - 0.86 + rust),
        ("sg_rust_dk", lambda q: wet(q) * 0.95 + 0.42 * grain(q.p, 42, o + 3, 30) - 1.10 + rust),
    ]


def _rub(p):
    """Where hands, shoulders and door frames have rubbed the paint away."""
    s = 0.0
    for (c, rad, w) in (((0, 0.03, 0.33), 0.05, 0.42), ((0, -0.10, 0.34), 0.05, 0.46), ((0, 0.018, 0.14), 0.035, 0.34), ((0.02, -0.05, 0.27), 0.035, 0.26),
                        ((-0.02, -0.02, 0.29), 0.03, 0.24), ((-0.03, -0.03, -0.33), 0.05, 0.32), ((0.03, -0.05, -0.26), 0.04, 0.34), ((0, -0.13, 0.13), 0.04, 0.4)):
        s = max(s, w * max(0.0, 1.0 - (Vector(p) - Vector(c)).length / rad) ** 0.6)
    return s


def _painted(o, more=0.0):
    """Orange paint over wood: sun-faded on top, knocked off the corners, dark in the dirt."""
    def off(q):
        return q.edge * 1.3 + 0.46 * grain(q.p, 40, o, 18) + _rub(q.p) + more
    return [
        ("sg_paint_lt", lambda q: 0.45 * q.n[1] + 0.5 * grain(q.p, 24, o + 11, 8) - 0.55),
        ("sg_paint_dk", lambda q: 0.6 * grain(q.p, 30, o + 5, 6) + 0.9 * min(q.nook, 0.6) - 0.42),
        ("sg_paint_dk", lambda q: off(q) - 0.60),       # the paint's broken rim
        ("sg_wood", lambda q: off(q) - 0.68),
        ("sg_wood_dk", lambda q: off(q) + 0.35 * grain(q.p, 120, o + 9, 14) - 1.0),
    ]


WEAR.update({
    "sg_steel": _steel(1.0, scuff=0.30, rust=0.24), "sg_barrel": _steel(5.0, scuff=-0.04, rust=0.06), "sg_shield": _steel(9.0, scuff=0.10, rust=0.20, chips=0.0),
    "sg_bolt": [("sg_scuff", lambda q: 0.7 * grain(q.p, 70, 2, 12) - 0.35)],
    "sg_paint": _painted(2.0, more=0.17),
    "sg_rubber": [("sg_rubber_lt", lambda q: q.edge * 1.2 + 0.6 * grain(q.p, 70, 6) - 0.72)],
    "sg_tape": [("sg_tape_dk", lambda q: 0.7 * grain(q.p, 48, 3) + 0.8 * min(q.nook, 0.5) - 0.42)],
    "sg_cloth": [("sg_cloth_lt", lambda q: q.edge * 1.0 + 0.6 * grain(q.p, 80, 8) - 0.62)],
    "sg_leather": [("sg_leather_lt", lambda q: q.edge * 1.3 + 0.6 * grain(q.p, 60, 4) - 0.66)],
    "sg_shell": [("sg_shell_dk", lambda q: 0.7 * grain(q.p, 60, 12) + 0.5 * min(q.nook, 0.6) - 0.52)],
    "sg_brass": [("sg_brass_dk", lambda q: 0.8 * grain(q.p, 75, 14) + 0.5 * min(q.nook, 0.6) - 0.55)],
})

BY, TY = 0.020, -0.0166                      # the bore's and the magazine tube's height


def _pin(x, y, z, r, mk="sg_scuff", slot=None):
    """A pin or screw head on a side face at x (its sign picks the side), domed, with a driver slot."""
    s = 1 if x > 0 else -1
    ob = turned([(x - s * 0.003, r), (x + s * 0.0006, r), (x + s * 0.0013, r * 0.86), (x + s * 0.0016, r * 0.55), (x + s * 0.0016, 0.0)],
                (0, y, z), mk, "x", sides=20)
    if slot is not None:
        carve(ob, [obox("Cut", (x + s * 0.0016, y, z), (0.0011, r * 0.2, r * 2), "sg_dark", pitch=slot)])
    return keep(ob, fine=0.003, own=True)


def _shell(c, axis, flip, p):
    """One 12 gauge shell about its middle c: ribbed hull, star-crimped mouth, rimmed brass head."""
    k = {"y": 1, "z": 2}[axis]

    def at(h):
        return c[k] + (h if flip else -h)
    hull_p = [(-0.0285, 0.0), (-0.0285, 0.0035), (-0.0303, 0.0062), (-0.0316, 0.0084), (-0.0312, 0.0098), (-0.0295, 0.0106), (-0.027, 0.0108), (0.017, 0.0108), (0.017, 0.0)]
    keep(turned([(at(h), r) for (h, r) in hull_p], c, "sg_shell", axis, sides=24,
                mods=lambda i, n: -0.0012 * (0.5 + 0.5 * math.cos(6 * 2 * math.pi * (i + 0.5) / 24)) if n in (1, 2) else 0.0), p=p, fine=0.009)
    head = [(0.0155, 0.0), (0.0155, 0.0108), (0.0158, 0.0112), (0.0165, 0.0113), (0.0335, 0.0113), (0.0342, 0.0110), (0.0347, 0.0112), (0.0352, 0.0121), (0.0362, 0.0124),
            (0.0372, 0.0121), (0.0376, 0.0113), (0.0376, 0.0052), (0.0368, 0.0046), (0.0366, 0.0038), (0.0372, 0.0030), (0.0374, 0.0)]
    keep(turned([(at(h), r) for (h, r) in head], c, "sg_brass", axis, sides=20), p=p, fine=0.012)


PART_INFO["shotgun"] = {
    "Pump": ((0.0, -0.03, -0.3), "slides back 9 cm along the magazine tube, its action bars with it", True),
    "Shell": ((0.0, -0.1, 0.0), "the shell a reload pushes into the loading port; hidden at rest", True),
    "Bolt": ((0.0125, 0.0185, -0.054), "slides back up to 7 cm with the pump, opening the ejection port", False),
    "Trigger": ((0.0, -0.0490, 0.0500), "tips back about 12 degrees about its top", False),
    "Safety": ((0.0, -0.0405, 0.0745), "pushes across 4 mm", False),
    "SlingRing": ((0.0, -0.0430, -0.5020), "swings about its lug, along the barrel", False),
    "SpareShell1": ((-0.0441, -0.0029, 0.0215), "lifts up out of its loop", False),
    "SpareShell2": ((-0.0441, -0.0057, -0.0088), "lifts up out of its loop", False),
    "SpareShell3": ((-0.0441, -0.0039, -0.0391), "lifts up out of its loop", False),
    "SpareShell4": ((-0.0441, -0.0065, -0.0694), "lifts up out of its loop", False),
    "Fixed_Receiver": (None, "the receiver with its ports, rib, screws and trigger guard", False),
    "Fixed_Barrel": (None, "the barrel, its collar, clamp and bead sight", False),
    "Fixed_MagTube": (None, "the magazine tube and its cap", False),
    "Fixed_HeatShield": (None, "the sheet with holes round the barrel, its bands and tape", False),
    "Fixed_ShellHolder": (None, "the leather plate and the elastic loops", False),
    "Fixed_Stock": (None, "stock, taped grip and rubber pad", False),
}


def shotgun():
    # ---- receiver: one humped steel body, its ports really open
    section("Fixed_Receiver")
    rec = [(-0.133, 0.0295, -0.052, 0.050, 0.017, 0.010), (0.030, 0.0295, -0.052, 0.050, 0.017, 0.010),
           (0.062, 0.0290, -0.051, 0.0475, 0.018, 0.010), (0.092, 0.0275, -0.048, 0.0395, 0.019, 0.011), (0.110, 0.0262, -0.045, 0.0325, 0.019, 0.012)]
    body = skin(rec, "sg_steel", step=0.012, ends=(0.0035, 0.002), n=7)
    cuts = [top_plate(rrect(-0.084, 0.016, -0.0135, 0.0135, 0.010), -0.075, -0.015, "sg_dark"),       # loading port, up from below
            side_plate(rrect(-0.094, -0.014, 0.004, 0.033, 0.009), 0.0165, 0.05, "sg_dark")]           # ejection port
    for s in (-1, 1):                                                                                   # the action bars' slots
        cuts.append(end_plate(rrect(min(s * 0.0166, s * 0.0224), max(s * 0.0166, s * 0.0224), -0.0245, -0.0085, 0.002), -0.15, -0.012, "sg_dark"))
        cuts.append(side_plate(fillet([(-0.122, -0.0335), (0.066, -0.0335), (0.066, -0.0365), (-0.122, -0.0365)], 0.0014, 3),
                               min(s * 0.0285, s * 0.04), max(s * 0.0285, s * 0.04), "sg_dark"))        # the trigger housing's seam
    for k in range(5):                                                                                  # five tally marks scratched in on the right
        cuts.append(obox("Cut", (0.0297, -0.0135, 0.019 + 0.0062 * k if k < 4 else 0.0283), (0.0009, 0.0095 if k < 4 else 0.0165, 0.0008), "sg_bare",
                         pitch=(4, -3, 5, -2, 62)[k]))
    keep(carve(body, cuts), bevel=0.0013, seg=2, fine=0.0050, deg=38)
    # the bolt waiting in the ejection port, its extractor claw on it
    keep(turned(lip(-0.098, -0.010, 0.0135, 0.002), (0.0125, 0.0185, 0), "sg_bolt", sides=28), p="Bolt", fine=0.005)
    keep(side_plate(rrect(-0.088, -0.056, 0.0155, 0.0215, 0.0025), 0.020, 0.0272, "sg_scuff"), p="Bolt", bevel=0.0008, fine=0.004)
    # sighting rib with cross cuts, let into the top
    rib = side_plate(fillet([(-0.126, 0.046), (0.036, 0.046), (0.030, 0.0532), (-0.122, 0.0532)], [0, 0, 0.004, 0.003], 4), -0.0062, 0.0062, "sg_steel")
    carve(rib, [obox("Cut", (0, 0.0542, -0.112 + 0.0105 * k), (0.02, 0.0020, 0.0017), "sg_steel") for k in range(14)])
    keep(rib, bevel=0.0007, seg=2, fine=0.006, edge=0.2)
    # the plugged scope-mount screw behind the rib, right under your eye
    top = turned([(0.0455, 0.0), (0.0455, 0.0050), (0.0494, 0.0050), (0.0501, 0.0043), (0.0504, 0.0028), (0.0504, 0.0)], (0, 0, 0.0535), "sg_scuff", "y", sides=24)
    keep(carve(top, [obox("Cut", (0, 0.0506, 0.0535), (0.0042, 0.0011, 0.0008), "sg_dark", yaw=35)]), fine=0.003, own=True)
    # collar the barrel screws into
    keep(turned(lip(-0.152, -0.128, 0.0262, 0.003), (0, BY, 0), "sg_steel", sides=40), fine=0.0055)
    for (y, z, r, a) in ((-0.0435, -0.088, 0.0042, 25), (-0.043, 0.056, 0.0042, -50), (-0.013, 0.073, 0.0058, 70)):
        for s in (-1, 1):
            _pin(s * (0.0292 if z < 0.06 else 0.0285), y, z, r, slot=a * s)

    # ---- barrel with a real bore, magazine tube with its knurled cap
    section("Fixed_Barrel")
    R = 0.0142

    def bored(ob):
        """Opens a piece that wraps the barrel, inside the barrel's wall, so nothing blocks the bore."""
        return carve(ob, [tube("Cut", (0, BY, -0.62), (0, BY, -0.21), 0.0166, "sg_dark", sides=few(24, 12))])
    muz = [(-0.13, 0.0), (-0.13, 0.0195), (-0.30, 0.0192), (-0.574, 0.0188), (-0.5765, 0.0196), (-0.5785, 0.0216), (-0.581, 0.0226), (-0.584, 0.0229), (-0.604, 0.0229),
           (-0.6073, 0.0222), (-0.6093, 0.0206), (-0.61, 0.0185), (-0.6093, 0.0163), (-0.6070, 0.0148), (-0.603, R), (-0.590, R), (-0.570, R), (-0.540, R), (-0.500, R), (-0.20, R), (-0.20, 0.0)]
    HOLLOWS.append((0.0, BY, R, -0.6065, -0.20))
    keep(turned(muz, (0, BY, 0), "sg_barrel", sides=48 if LITE else 40), fine=0.0110, edge=0.35)
    keep(turned([(-0.12, 0.0), (-0.12, 0.0178), (-0.54, 0.0178), (-0.54, 0.0)], (0, TY, 0), "sg_barrel", sides=30), p="Fixed_MagTube", fine=0.011)
    cap = [(-0.530, 0.0), (-0.530, 0.0188), (-0.5315, 0.0203), (-0.534, 0.0209), (-0.5365, 0.0209), (-0.538, 0.0199), (-0.541, 0.0207), (-0.557, 0.0207), (-0.560, 0.0199), (-0.5615, 0.0206),
           (-0.5650, 0.0204), (-0.5688, 0.0188), (-0.5712, 0.0160), (-0.5725, 0.0115), (-0.5722, 0.0098), (-0.5700, 0.0086), (-0.5690, 0.0075), (-0.5690, 0.0)]
    keep(turned(cap, (0, TY, 0), "sg_steel", sides=56, mods=lambda i, k: (0.00075 if i % 2 else -0.00075) if k in (6, 7) else 0.0), p="Fixed_MagTube", fine=0.0075)

    # ---- heat shield: a bent sheet standing off the barrel on two bands, holes through it
    section("Fixed_HeatShield")
    shield = arc_shell((0, BY), 0.0262, 0.0284, -22, 202, -0.474, -0.163, "sg_shield", n=36)
    holes = []
    for row, a in enumerate((8, 41, 74, 106, 139, 172)):
        for k in range(10):
            z = -0.4495 + 0.0275 * k + (0.01375 if row % 2 else 0.0)
            if z > -0.185:
                continue
            d = Vector((math.cos(math.radians(a)), math.sin(math.radians(a))))
            p0, p1 = Vector((d.x * 0.0235, BY + d.y * 0.0235, z)), Vector((d.x * 0.034, BY + d.y * 0.034, z))
            holes.append(tube("Cut", p0, p1, 0.0062, "sg_shield", sides=few(14, 6)))
    keep(carve(shield, holes), bevel=0.0006, seg=1, fine=0.0130, deg=40, edge=0.16)
    for z0, z1 in ((-0.4785, -0.4645), (-0.1755, -0.1615)):
        keep(arc_shell((0, BY), 0.0172, 0.0300, -30, 210, z0, z1, "sg_steel", n=36), bevel=0.0022, seg=3, fine=0.006)
        for s in (-1, 1):
            _pin(s * 0.0298, BY + 0.001, (z0 + z1) / 2, 0.0036, slot=s * 30)

    # ---- clamp that ties the barrel to the magazine, its bolt, and the sling ring under it
    section("Fixed_Barrel")
    keep(bored(end_plate(round_hull([(0, BY, 0.0238), (0, TY, 0.0222)], 48), -0.512, -0.492, "sg_steel")), bevel=0.0032, seg=4, fine=0.006)
    for s in (-1, 1):
        keep(turned([(s * 0.0185, 0.0), (s * 0.0185, 0.0068), (s * 0.0262, 0.0068), (s * 0.0272, 0.0060), (s * 0.0274, 0.0045), (s * 0.0274, 0.0)], (0, 0.0005, -0.502), "sg_scuff", "x",
                    sides=6 if s > 0 else 24), bevel=0.0007 if s > 0 else 0.0, seg=2, fine=0.004)
    keep(side_plate(fillet([(-0.5085, -0.036), (-0.4955, -0.036), (-0.4955, -0.0475), (-0.5085, -0.0475)], [0, 0, 0.005, 0.005], 5), -0.0042, 0.0042, "sg_steel"), bevel=0.0012, fine=0.005)
    keep(rod([(0.0115 * math.sin(2 * math.pi * k / 28), -0.0555 - 0.0125 * math.cos(2 * math.pi * k / 28), -0.502) for k in range(28)], (0.0023, 0.0023), "sg_scuff", sides=10, closed=True), p="SlingRing", fine=0.02)

    # ---- bead sight on its ramp
    section("Fixed_Barrel")
    keep(side_plate(fillet([(-0.6035, 0.037), (-0.5605, 0.037), (-0.5625, 0.0425), (-0.583, 0.0598), (-0.5965, 0.0598), (-0.6035, 0.050)], [0, 0, 0.002, 0.006, 0.003, 0.005], 5), -0.0042, 0.0042, "sg_steel"), bevel=0.0013, fine=0.004)
    keep(turned([(0.0575, 0.0), (0.0575, 0.0034), (0.0605, 0.0034)] + [(0.0662 - 0.0058 * math.cos(t), 0.0058 * math.sin(t)) for t in [0.65 + 0.27 * k for k in range(10)]] + [(0.072, 0.0)], (0, 0, -0.5895), "sg_bead", "y", sides=20), fine=0.004)

    # ---- duct tape holding barrel, shield and magazine together: three turns, none of them straight
    section("Fixed_HeatShield")
    wrap = [(0, BY, 0.0288), (0, TY, 0.0184)]
    for i, (z0, z1, g, tilt) in enumerate(((-0.452, -0.426, 0.0012, 0.05), (-0.441, -0.414, 0.0021, -0.07), (-0.457, -0.436, 0.0026, 0.10))):
        out = round_hull([(x, y, r + g) for (x, y, r) in wrap], 40)
        rings = []
        for (z, d) in ((z0, -g - 0.0012), (z0, -0.0003), (z0 + 0.0006, 0.0)) + tuple((z0 + (z1 - z0) * f, 0.0) for f in (0.2, 0.4, 0.6, 0.8)) + ((z1 - 0.0006, 0.0), (z1, -0.0003), (z1, -g - 0.0012)):
            rings.append([(x + (x / 0.03) * d, y + ((y - 0.003) / 0.045) * d, z + tilt * (y - 0.003) + 0.0009 * noise.noise(Vector((x * 70, y * 70, i * 3 + (z > (z0 + z1) / 2))))) for (x, y) in
                          [(px * (1 + 0.012 * noise.noise(Vector((px * 60, py * 60, z * 90 + i * 5)))), py) for (px, py) in out]])
        keep(bored(loft_rings("Tape", rings, "sg_tape", sharp=180)), fine=0.010)

    # ---- shell saddle: a leather plate on two screws, an elastic looping over four spare shells
    section("Fixed_ShellHolder")
    keep(side_plate(rrect(-0.0995, 0.0510, -0.029, 0.024, 0.010), -0.0345, -0.0285, "sg_leather"), bevel=0.0018, seg=2, fine=0.007)
    for z in (-0.0930, 0.0445):
        _pin(-0.0345, -0.002, z, 0.0048, "sg_brass", slot=40 if z > 0 else -15)
    zs = [0.0215 - 0.0303 * k for k in range(4)]
    outer = [(zs[-1] - 0.0172, -0.0330)]
    for z in reversed(zs):
        outer += [(z - 0.0147, -0.0362)] + [(z + 0.0130 * math.sin(math.radians(a)), -0.0450 - 0.0130 * math.cos(math.radians(a))) for a in range(-80, 81, 16)] + [(z + 0.0147, -0.0362)]
    outer += [(zs[0] + 0.0172, -0.0330)]
    for (y0, y1) in ((-0.0205, -0.0035),):
        keep(top_plate(outer, y0, y1, "sg_cloth"), bevel=0.0011, seg=3, fine=0.005, deg=42)
    for k, z in enumerate(zs):
        _shell((-0.0441, -0.0045 + (0.0016, -0.0012, 0.0006, -0.002)[k], z), "y", True, "SpareShell%d" % (k + 1))

    # ---- trigger and guard
    section("Fixed_Receiver")
    guard = fillet([(0.0195, -0.047), (0.098, -0.047), (0.098, -0.072), (0.083, -0.0845), (0.034, -0.0845), (0.0195, -0.068)], [0, 0, 0, 0.012, 0.026, 0.022], 8)
    hole = fillet([(0.0245, -0.0525), (0.081, -0.0525), (0.081, -0.0715), (0.076, -0.0797), (0.036, -0.0797), (0.0245, -0.0665)], [0.005, 0.005, 0.009, 0.009, 0.022, 0.017], 8)
    keep(side_plate(guard, -0.0058, 0.0058, "sg_steel", holes=[hole]), bevel=0.0011, seg=2, fine=0.006, edge=0.5)
    trig = [(0, -0.049, 0.050), (0, -0.056, 0.0515), (0, -0.063, 0.0510), (0, -0.0695, 0.0480), (0, -0.0745, 0.0435)]
    keep(rod(trig, [(0.0042, 0.0046), (0.0042, 0.0042), (0.0042, 0.0034), (0.0040, 0.0028), (0.0036, 0.0022)], "sg_bare"), p="Trigger", fine=0.02)
    keep(turned(lip(-0.0335, 0.0335, 0.0046, 0.0012), (0, -0.0405, 0.0745), "sg_safety", "x", sides=18), p="Safety", fine=0.005)   # safety button

    # ---- stock: wrist, grip and butt melted into one carved piece
    section("Fixed_Stock")
    butt = [(0.100, 0.0245, -0.038, 0.0300, 0.017, 0.012), (0.128, 0.0215, -0.040, 0.0190, 0.015, 0.015), (0.152, 0.0195, -0.048, 0.0165, 0.015, 0.015), (0.182, 0.0205, -0.060, 0.0265, 0.015, 0.015),
            (0.215, 0.0225, -0.072, 0.0325, 0.016, 0.016), (0.290, 0.0240, -0.092, 0.0315, 0.017, 0.017), (0.352, 0.0255, -0.107, 0.0285, 0.018, 0.018)]
    G0, G1 = Vector((0, -0.028, 0.094)), Vector((0, -0.1308, 0.1265))
    ax = (G1 - G0).normalized()
    fw = Vector((0, ax.z, -ax.y))     # across the grip, backwards

    def grip_at(x, y, t):             # t meters down the grip, y across it
        q = G0 + ax * t + fw * y
        return (x, q.y, q.z)
    ln = (G1 - G0).length
    gst = [(0.0, 0.0215, -0.0220, 0.030, 0.016, 0.012), (0.030, 0.0185, -0.0185, 0.0225, 0.014, 0.012), (0.060, 0.0198, -0.0215, 0.0205, 0.014, 0.013), (0.090, 0.0200, -0.0205, 0.0230, 0.014, 0.013), (ln, 0.0212, -0.0225, 0.0265, 0.014, 0.013)]
    wood = merge([skin(butt, "sg_paint", step=0.006, ends=(0.001, 0.0015)), skin(gst, "sg_paint", step=0.006, ends=(0.002, 0.006), frame=lambda x, y, z: grip_at(x, y, z))],
                 voxel=0.0026, smooth=7, ratio=0.20)
    keep(wood, fine=0.02)
    # hockey tape round the grip, each turn lapping the last
    keep(skin(gst, "sg_cloth", step=0.0016, ends=0.0010, z0=0.041, z1=ln - 0.011, frame=lambda x, y, z: grip_at(x, y, z + 0.18 * y),
              grow=lambda z: 0.0020 if LITE else 0.0012 + 0.0015 * (((z + 0.002) / 0.0102) % 1.0)), fine=0.010)
    # duct tape round the butt, over the crack
    for (z0, z1, sl, g) in ((0.213, 0.237, 0.10, 0.0011), (0.228, 0.251, -0.06, 0.0019)):
        keep(skin(butt, "sg_tape", step=0.006, ends=0.0008, z0=z0, z1=z1, grow=lambda z, g=g: g,
                  frame=lambda x, y, z, sl=sl: (x, y, z + sl * (y + 0.03) + 0.0008 * noise.noise(Vector((x * 90, y * 90, z0 * 50))))), fine=0.010)
    # recoil pad: a pale spacer, then rubber with vents right through it
    keep(skin(butt, "sg_white", step=0.004, ends=0.0006, z0=0.3505, z1=0.3545, grow=lambda z: 0.0010), fine=0.012)
    pad = skin([(0.3535, 0.0262, -0.1085, 0.0295, 0.018, 0.018), (0.366, 0.0268, -0.1095, 0.0300, 0.018, 0.018), (0.379, 0.0262, -0.1085, 0.0285, 0.018, 0.018)], "sg_rubber", step=0.007, ends=(0.0012, 0.006))
    keep(carve(pad, [side_plate(rrect(0.3595, 0.3695, -0.0925 + 0.0215 * k, -0.0795 + 0.0215 * k, 0.0045), -0.05, 0.05, "sg_rubber") for k in range(5)]), bevel=0.0010, seg=2, fine=0.016, deg=40)
    # sling stud under the butt
    keep(turned([(-0.1055, 0.0), (-0.1055, 0.0042), (-0.104, 0.0054), (-0.1015, 0.0054), (-0.100, 0.0040), (-0.090, 0.0040), (-0.090, 0.0)], (0, 0, 0.306), "sg_scuff", "y", sides=18), fine=0.004)

    # ---- pump: a corncob hand guard round the tube on two steel action bars (racks; origin at its center)
    fore = [(-0.372, 0.0268, -0.0500, -0.0055, 0.016, 0.018), (-0.352, 0.0312, -0.0560, -0.0040, 0.017, 0.020), (-0.300, 0.0322, -0.0575, -0.0035, 0.017, 0.021), (-0.250, 0.0312, -0.0560, -0.0040, 0.017, 0.020), (-0.229, 0.0275, -0.0510, -0.0050, 0.016, 0.018)]

    def cob(z):
        t = (z + 0.357) / 0.0142
        if t < 0 or t > 8:
            return 0.0
        f = abs((t % 1.0) - 0.5) * 2      # 0 mid-rib, 1 in the groove
        return -0.0030 * max(0.0, (f - 0.45) / 0.55) ** 1.5
    grip = skin(fore, "sg_paint", step=0.0071 / 4 if LITE else 0.0016, ends=0.0050, grow=cob)
    # hollow: it slides along the tube, and clears the barrel above
    carve(grip, [tube("Cut", (0, TY, -0.40), (0, TY, -0.20), 0.0183, "sg_dark", sides=few(24, 10)),
                 tube("Cut", (0, BY, -0.40), (0, BY, -0.20), 0.0204, "sg_dark", sides=few(24, 10))])
    keep(grip, p="Pump", fine=0.0085)
    for s in (-1, 1):
        keep(end_plate(rrect(min(s * 0.0174, s * 0.0216), max(s * 0.0174, s * 0.0216), -0.0232, -0.0098, 0.0014, n=3), -0.262, -0.112, "sg_scuff"), p="Pump", bevel=0.0008, seg=2, fine=0.008)
    # ---- the shell a reload pushes in (hidden at rest)
    _shell((0.0, -0.1, 0.0), "z", True, "Shell")
    sights((0.0, 0.072, 0.06), (0.0, 0.072, -0.5895))
    muzzle(-0.61, BY)
    return pivots_of("shotgun")
