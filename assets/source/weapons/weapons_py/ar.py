# The assault rifle (keter, 2026-12-15: "go B"): a scrapyard AK. A stamped receiver and ribbed dust
# cover, a vented sheet-steel hand guard held by two bands and a hose clamp, a plate-steel skeleton
# stock bolted to a tang and welded on, a taped magazine, a pronged muzzle, and a
# clean open red dot, two horns and no top bar, on a side rail (docs/decisions/2026-12-10-ak-red-dot.md).
# Exec'd by weapons.py after gunkit.py; uses the shotgun's shared metal, tape and cloth colors.
# Sight line, muzzle, pivots and the grip stay where the hands and aiming expect them.
COLORS.update({"ak_blue": (0.050, 0.185, 0.53), "ak_blue_lt": (0.105, 0.30, 0.68), "ak_blue_dk": (0.022, 0.085, 0.27), "ak_steel": (0.125, 0.130, 0.145), "ak_cover": (0.165, 0.170, 0.185),
               "ak_dark": (0.060, 0.062, 0.070), "ak_mag": (0.095, 0.097, 0.108), "ak_optic": (0.050, 0.051, 0.056), "ak_shine": (0.40, 0.41, 0.43), "ak_glass": (0.30, 0.31, 0.32)})
METAL |= {"ak_steel", "ak_cover", "ak_dark", "ak_mag", "ak_shine", "ak_optic"}
AR_RUB = [(0.024, 0.022, 0.030), (0.024, 0.022, 0.070), (0.024, 0.022, 0.105), (0.026, 0.004, 0.100)]   # where the handle and the lever rub

# where the paint took knocks: the guard's front and rear, under the hand, the stock's heel, toe and strut
AR_CHIPS = [(0.018, 0.036, -0.350), (-0.016, 0.040, -0.335), (0.030, -0.018, -0.190), (-0.029, 0.000, -0.215), (0.000, 0.046, -0.185), (-0.020, -0.026, -0.300), (0.028, 0.010, -0.275),
            (0.0, -0.098, 0.285), (0.0, 0.018, 0.295), (0.0, -0.050, 0.205), (0.0, 0.018, 0.150)]


def _ar_wear(q):
    return q.edge * (0.7 if LITE else 1.25) + 0.55 * grain(q.p, 42, 31.0, 18) + 0.50 * near(q.p, AR_CHIPS, 0.026)


def _ar_metal(o, s=0.0):
    """Steel: scuffs at the corners, bright where hands and parts rub, rust in the corners."""
    return [("sg_scuff", lambda q: q.edge * 1.15 + 0.45 * grain(q.p, 46, o, 24) + 0.18 * near(q.p, AR_RUB, 0.020) - 0.62 + s),
            ("ak_shine", lambda q: q.edge * 1.6 + 0.4 * grain(q.p, 80, o + 9, 40) - 1.04 + s),
            ("sg_rust", lambda q: 0.55 * min(q.nook, 0.7) + 0.6 * grain(q.p, 34, o + 4, 20) - 0.60 - (1.0 if q.p[2] < -0.15 and q.p[0] ** 2 + q.p[1] ** 2 < 1.5e-4 else 0.0))]


WEAR.update({
    "ak_blue": [("ak_blue_lt", lambda q: 0.4 * q.n[1] + 0.55 * grain(q.p, 22, 5.0, 9) - 0.50), ("ak_blue_dk", lambda q: 0.6 * grain(q.p, 30, 8.0, 8) + 0.9 * min(q.nook, 0.6) - 0.46),
                ("ak_blue_dk", lambda q: _ar_wear(q) - 0.52), ("sg_scuff", lambda q: _ar_wear(q) - 0.60), ("sg_rust", lambda q: _ar_wear(q) + 0.5 * grain(q.p, 60, 3.0, 40) - 1.10)],
    "ak_steel": _ar_metal(2.0), "ak_cover": _ar_metal(7.0, 0.04), "ak_dark": _ar_metal(12.0, -0.06), "ak_mag": _ar_metal(17.0, -0.02),
    "ak_optic": [("sg_scuff", lambda q: q.edge * (0.3 if LITE else 0.9) + 0.45 * grain(q.p, 60, 4, 30) - 0.72)],
})

PART_INFO["ar"] = {
    "Mag": ((0.0, -0.04, -0.075), "the magazine: tips forward and drops out of its well", True),
    "Rounds": ((0.0, -0.04, -0.075), "the magazine's top rounds: the game hangs them on it, and hides them when it is empty", True),
    "Charge": ((0.036, 0.022, 0.03), "the bolt carrier and its handle: slides back 7.5 cm, opening the ejection port", True),
    "Lens": ((0.0, 0.1073, 0.057), "the red dot's glass; stays in its frame (the game draws the dot on it)", True),
    "Trigger": ((0.0, -0.0360, -0.0040), "tips back about 12 degrees about its top", False),
    "Safety": ((0.0244, 0.0020, 0.1060), "the long lever: tips down 14 degrees about its rear pin to fire", False),
    "MagCatch": ((0.0, -0.0385, -0.0420), "the paddle behind the magazine: tips forward 12 degrees to let it go", False),
    "SightDial": ((0.0160, 0.0680, 0.0200), "the red dot's brightness dial: turns about its axis, left to right", False),
    "SlingRing": ((0.0, -0.0290, -0.4945), "swings about its lug, along the barrel", False),
    "Fixed_Receiver": (None, "the receiver with its rivets, magazine well, trigger guard and rear sight block", False),
    "Fixed_Cover": (None, "the ribbed dust cover and the spring guide's button", False),
    "Fixed_Barrel": (None, "barrel, pronged muzzle, gas tube and block, cleaning rod", False),
    "Fixed_Handguard": (None, "the vented sheet guard, its two bands and the hose clamp", False),
    "Fixed_Optic": (None, "the red dot's rail, straps, body and two horns", False),
    "Fixed_Grip": (None, "the wrapped pistol grip and its cap", False),
    "Fixed_Stock": (None, "tang, welds, skeleton stock, wrapped comb and tire-rubber pad", False),
}

AR_TUBE = 0.034                                     # the gas tube's height
AR_SIGHT, AR_GLASS = 0.106, 0.057                   # the sight line, and the glass along the gun
AR_WIN = (0.0205, AR_SIGHT + 0.0013, 0.0150)        # the window: half width, middle (aimed, the gun tips 4.5 degrees nose-down), half height


def _ar_pin(x, y, z, r, mk="sg_scuff", slot=None, own=True):
    """A rivet (no slot) or screw head on a side face at x; its sign picks the side."""
    s = 1 if x > 0 else -1
    ob = turned([(x - s * 0.0035, 0.0), (x - s * 0.0035, r), (x + s * 0.0005, r), (x + s * 0.0013, r * 0.84), (x + s * 0.0018, r * 0.5), (x + s * 0.0019, 0.0)], (0, y, z), mk, "x", sides=18)
    if slot is not None:
        carve(ob, [obox("Cut", (x + s * 0.0019, y, z), (0.0011, r * 0.2, r * 2), "sg_dark", pitch=slot)])
    return keep(ob, fine=0.005, own=own)


def _ar_side(poly, s, xa, xb, mk, **kw):
    return side_plate(poly, min(s * xa, s * xb), max(s * xa, s * xb), mk, **kw)


def _ar_lean(G0, G1):
    ax = (G1 - G0).normalized()
    fw = Vector((0, ax.z, -ax.y))

    def at(x, y, t):
        q = G0 + ax * t + fw * y
        return (x, q.y, q.z)
    return at, (G1 - G0).length


def _ar_arc(top, a0, a1, ln):
    """Down a curved magazine: (x, y across, t along) -> point."""
    n = 60
    ps, c = [], Vector((top[0], top[1], top[2]))
    for k in range(n + 1):
        w = math.radians(a0 + (a1 - a0) * k / n)
        ps.append((c.copy(), w))
        c = c + Vector((0, -math.cos(w), -math.sin(w))) * (ln / n)

    def at(x, y, t):
        f = t / ln * n
        k = max(0, min(n - 1, int(math.floor(f))))
        (c0, w0), (c1, w1) = ps[k], ps[k + 1]
        w = w0 + (w1 - w0) * (f - k)
        q = c0 + (c1 - c0) * (f - k) + Vector((0, -math.sin(w), math.cos(w))) * y
        return (top[0] + x, q.y, q.z)
    return at


def _ar_rounds(top):
    """The two rounds showing at the top of a loaded magazine."""
    for (x, t) in ((0.0045, -0.003), (-0.0045, 0.007)):
        for ob in (turned([(h + top[2], q) for (h, q) in ((0.026, 0.0), (0.026, 0.0062), (-0.008, 0.0062), (-0.013, 0.0046), (-0.013, 0.0))], (top[0] + x, top[1] - t + 0.001, top[2]), "sg_brass", "z", sides=18),
                   turned([(h + top[2], q) for (h, q) in ((-0.012, 0.0), (-0.012, 0.0043), (-0.018, 0.0036), (-0.0235, 0.0020), (-0.0250, 0.0))], (top[0] + x, top[1] - t + 0.001, top[2]), "sg_bare", "z", sides=18)):
            keep(ob, fine=0.006, p="Rounds")


def _ar_magazine(top=(0.0, -0.022, -0.074), ln=0.178, mk="ak_mag"):
    at = _ar_arc(top, 6.0, 37.0, ln)
    st = [(0.0, 0.0155, -0.0300, 0.0300, 0.006, 0.006), (0.06, 0.0158, -0.0305, 0.0305, 0.006, 0.006), (ln, 0.0160, -0.0300, 0.0300, 0.006, 0.006)]
    keep(skin(st, mk, step=0.006, ends=(0.0015, 0.002), frame=at), fine=0.008, p="Mag")
    for s in (-1, 1):                       # pressed ribs
        for (y, t0) in ((-0.0185, 0.034), (-0.0062, 0.034), (0.0062, 0.034), (0.0185, 0.034)):
            m = 14
            keep(rod([at(s * 0.0158, y, t0 + (ln - 0.020 - t0) * k / m) for k in range(m + 1)], (0.0021, 0.0034), mk, sides=10, steps=1), fine=0.012, edge=0.3, p="Mag")
    for y in (-0.0306, 0.0303):             # spines front and back
        keep(rod([at(0.0, y, 0.030 + (ln - 0.034) * k / 14) for k in range(15)], (0.0055, 0.0016), mk, sides=10, steps=1), fine=0.012, edge=0.3, p="Mag")
    keep(skin([(ln - 0.007, 0.0178, -0.0330, 0.0325, 0.006, 0.006), (ln + 0.005, 0.0178, -0.0330, 0.0325, 0.006, 0.006)], "ak_steel", step=0.006, ends=0.0016, frame=lambda x, y, t: at(x, y, min(t, ln) + max(0, t - ln))), fine=0.007, p="Mag")
    return at


def ar():
    # ---- receiver: a stamped box with real openings: magazine well, ejection port, the handle's slot
    section("Fixed_Receiver")
    body = skin([(-0.165, 0.0235, -0.040, 0.026, 0.004, 0.004), (0.128, 0.0235, -0.040, 0.026, 0.004, 0.004)], "ak_steel", step=0.012, ends=(0.002, 0.002), n=5)

    def action_cuts(low=0.0150, deep=0.0110, e=0.0):
        """The port and slot through the skin, and the room behind it the bolt carrier slides back in (the cover is cut lower: its foot hides inside the receiver)."""
        port = fillet([(-0.058 - e, low), (0.112 + e, low), (0.112 + e, 0.0285), (0.022, 0.0285), (0.016, 0.0385), (-0.058 - e, 0.0385)], [0.004, 0.005, 0.005, 0.003, 0.003, 0.004], 4)
        return [side_plate(port, deep, 0.05, "sg_dark"), side_plate(rrect(-0.0575, 0.1115, low + 0.0002, 0.0383, 0.002, n=3), deep + 0.0002, 0.0196, "sg_dark")]
    cuts = action_cuts() + [top_plate(rrect(-0.1095, -0.0398, -0.0176, 0.0176, 0.003, n=4), -0.06, -0.0226, "sg_dark")]   # its roof stops the magazine
    cuts += [_ar_side(rrect(-0.094, -0.054, -0.030, -0.006, 0.005), s, 0.0222, 0.04, "ak_steel") for s in (-1, 1)]      # the pressed dimples over the magazine
    keep(carve(body, cuts), bevel=0.0012, seg=2, fine=0.0075, deg=38)
    for s in (-1, 1):
        for (y, z, r) in ((0.012, -0.146, 0.0046), (-0.022, -0.146, 0.0046), (-0.032, -0.120, 0.0040), (0.006, -0.112, 0.0040), (-0.030, 0.116, 0.0046), (-0.028, 0.030, 0.0036), (-0.024, -0.026, 0.0036)):
            _ar_pin(s * 0.0235, y, z, r)
    keep(skin([(-0.1665, 0.0165, 0.010, 0.0500, 0.007, 0.002), (-0.150, 0.0165, 0.010, 0.0545, 0.007, 0.002), (-0.0965, 0.0160, 0.010, 0.0545, 0.007, 0.002)], "ak_steel", step=0.006, ends=0.0016), fine=0.008)
    for s in (-1, 1):
        _ar_pin(s * 0.0165, 0.0400, -0.136, 0.0036, slot=35 * s)
    guard = fillet([(-0.0385, -0.036), (0.052, -0.036), (0.052, -0.0645), (-0.026, -0.0645), (-0.0385, -0.054)], [0, 0, 0.004, 0.016, 0.010], 7)
    hole = fillet([(-0.0345, -0.041), (0.041, -0.041), (0.041, -0.0605), (-0.024, -0.0605), (-0.0345, -0.052)], [0.003, 0.004, 0.006, 0.013, 0.008], 7)
    keep(side_plate(guard, -0.0062, 0.0062, "ak_steel", holes=[hole]), bevel=0.0010, seg=2, fine=0.008, edge=0.5)
    keep(rod([(0, -0.036, -0.004), (0, -0.044, -0.0025), (0, -0.051, -0.0040), (0, -0.0565, -0.0085)], [(0.0040, 0.0044), (0.0040, 0.0038), (0.0038, 0.0030), (0.0034, 0.0022)], "sg_bare"), p="Trigger", fine=0.02)
    keep(side_plate(fillet([(-0.0395, -0.0385), (-0.0440, -0.0385), (-0.0440, -0.0500), (-0.0425, -0.0590), (-0.0398, -0.0590), (-0.0392, -0.0480)], [0, 0, 0.004, 0.001, 0.001, 0.004], 4), -0.0075, 0.0075, "sg_scuff"),
         p="MagCatch", bevel=0.0008, seg=2, fine=0.006, edge=0.4)
    # the long safety lever on its pin, a thumb shelf on its tip
    lev = fillet([(0.116, -0.004), (0.116, 0.011), (0.100, 0.0125), (0.020, 0.0110), (-0.006, 0.006), (-0.006, -0.001), (0.020, 0.0035), (0.090, 0.002), (0.100, -0.010), (0.112, -0.010)], [0.006, 0.006, 0.004, 0.02, 0.003, 0.003, 0.02, 0.006, 0.004, 0.004], 5)
    keep(side_plate(lev, 0.0232, 0.0258, "sg_scuff"), p="Safety", bevel=0.0008, seg=2, fine=0.007, edge=0.5)
    keep(side_plate(fillet([(0.000, 0.0005), (0.010, 0.0025), (0.010, 0.0065), (0.000, 0.0045)], 0.0012, 3), 0.0250, 0.0310, "sg_scuff"), p="Safety", bevel=0.0006, fine=0.006)
    _ar_pin(0.0260, 0.002, 0.106, 0.0058, "ak_steel", slot=20)

    # ---- dust cover: a thin humped lid with pressed ribs
    section("Fixed_Cover")

    def ribs(z):
        for c in (-0.070, 0.004, 0.024, 0.044, 0.094):
            d = abs(z - c)
            if d < 0.0060:
                return 0.0013 * (0.5 + 0.5 * math.cos(math.pi * d / 0.0060))
        return 0.0
    cov = skin([(-0.0985, 0.0222, 0.016, 0.0510, 0.019, 0.003), (0.100, 0.0222, 0.016, 0.0510, 0.019, 0.003), (0.1235, 0.0215, 0.016, 0.0470, 0.019, 0.003)], "ak_cover", step=0.0016, ends=(0.0015, 0.006), grow=ribs, n=8)
    keep(carve(cov, action_cuts(0.0100, 0.0100, 0.0006)), bevel=0.0007, seg=1, fine=0.0065, deg=50)
    keep(turned([(0.118, 0.0), (0.118, 0.0060), (0.1310, 0.0060), (0.1325, 0.0048), (0.1325, 0.0)], (0, 0.036, 0), "sg_scuff", sides=20), fine=0.007)
    # the bolt carrier in the port: a long bar with a cam cut, the round bolt head ahead of it, its handle
    bar = side_plate(fillet([(-0.046, 0.0166), (0.035, 0.0166), (0.035, 0.0372), (-0.030, 0.0372), (-0.046, 0.0330)], [0.001, 0.002, 0.003, 0.004, 0.003], 4), 0.0118, 0.0190, "ak_shine")
    keep(carve(bar, [side_plate(fillet([(-0.034, 0.0235), (-0.012, 0.0235), (-0.004, 0.0300), (-0.012, 0.0330), (-0.020, 0.0290), (-0.034, 0.0290)], 0.002, 4), 0.0176, 0.03, "sg_dark")]), p="Charge", bevel=0.0009, seg=2, fine=0.007, edge=0.4)
    keep(turned(lip(-0.0550, -0.0440, 0.0035, 0.0008), (0.0155, 0.0245, 0), "sg_scuff", sides=18), p="Charge", fine=0.006)
    keep(turned([(0.0150, 0.0), (0.0150, 0.0046), (0.036, 0.0042), (0.040, 0.0060), (0.047, 0.0072), (0.0505, 0.0066), (0.0525, 0.0040), (0.0525, 0.0)], (0, 0.022, 0.030), "sg_scuff", "x", sides=22), p="Charge", fine=0.007)

    # ---- barrel with a real bore, pronged muzzle, gas tube and block
    section("Fixed_Barrel")
    R = 0.0075
    HOLLOWS.append((0.0, 0.0, R + 0.0004, -0.5445, -0.2))
    keep(ring([(-0.150, R)] + lip(-0.150, -0.545, 0.0125, 0.0012) + [(-0.545, R), (-0.48, R), (-0.40, R), (-0.28, R), (-0.150, R)], (0, 0, 0), "ak_dark", sides=36), fine=0.012, edge=0.4)
    prong = ring([(-0.526, 0.0105)] + lip(-0.526, -0.584, 0.0180, 0.0018) + [(-0.584, 0.0118), (-0.548, 0.0118), (-0.544, 0.0105), (-0.526, 0.0105)], (0, 0, 0), "ak_steel", sides=48)
    cut = []
    for k in range(4):
        a = math.radians(45 + 90 * k)
        d = Vector((math.cos(a), math.sin(a), 0))
        T = Vector((-d.y, d.x, 0))
        cut.append(plate("Cut", rrect(-0.600, -0.5520, -0.0042, 0.0042, 0.0040, n=5), [], lambda u, v, w, d=d, T=T: tuple(d * w + T * v + Vector((0, 0, u))), 0.006, 0.03, "ak_steel"))
    keep(carve(prong, cut), bevel=0.0010, seg=2, fine=0.007)
    keep(ring([(-0.5200, 0.0105)] + lip(-0.5200, -0.5268, 0.0158, 0.0010, 3) + [(-0.5268, 0.0105), (-0.5200, 0.0105)], (0, 0, 0), "sg_scuff", sides=48, mods=lambda i, k: (0.0006 if i % 2 else 0.0) if 2 <= k <= 7 else 0.0), fine=0.007, own=True)
    keep(turned(lip(-0.412, -0.160, 0.0108, 0.001), (0, AR_TUBE, 0), "ak_steel", sides=30), fine=0.014, edge=0.4)

    def bored(ob):
        """Opens a piece that wraps the barrel, inside the barrel's wall, so nothing blocks the bore."""
        return carve(ob, [tube("Cut", (0, 0, -0.56), (0, 0, -0.15), 0.0100, "sg_dark", sides=few(24, 12))])
    keep(bored(end_plate(round_hull([(0, 0, 0.0170), (0, AR_TUBE, 0.0118)], 44), -0.4320, -0.4020, "ak_steel")), bevel=0.0022, seg=3, fine=0.008)
    for s in (-1, 1):
        _ar_pin(s * 0.0158, 0.0130, -0.4170, 0.0034)
    keep(bored(end_plate(round_hull([(0, 0, 0.0172), (0, -0.0160, 0.0085)], 40), -0.5050, -0.4840, "ak_steel")), bevel=0.0018, seg=3, fine=0.008)
    keep(turned([(-0.5120, 0.0)] + lip(-0.5120, -0.350, 0.0036, 0.001) + [(-0.350, 0.0)], (0, -0.0157, 0), "sg_scuff", sides=14), fine=0.014)
    keep(side_plate(fillet([(-0.5000, -0.0225), (-0.4890, -0.0225), (-0.4890, -0.0335), (-0.5000, -0.0335)], [0, 0, 0.0045, 0.0045], 5), -0.0038, 0.0038, "ak_steel"), bevel=0.0010, fine=0.006, own=True)
    tri = fillet([(-0.0150, -0.0510), (0.0150, -0.0510), (0.0060, -0.0285), (-0.0060, -0.0285)], [0.0045, 0.0045, 0.0035, 0.0035], 6)
    keep(rod([(x, y, -0.4945) for (x, y) in tri], (0.0019, 0.0019), "sg_scuff", sides=10, closed=True), p="SlingRing", fine=0.02, own=True)

    # ---- hand guard: one bent sheet, slots right through it, a band at each end, a hose clamp
    section("Fixed_Handguard")

    def wrap(g, n=60):
        return round_hull([(-0.007, -0.0060, 0.0245 + g), (0.007, -0.0060, 0.0245 + g), (0, 0.0300, 0.0170 + g)], n)
    sheet = end_plate(wrap(0.0), -0.3620, -0.1640, "ak_blue", holes=[wrap(-0.0023)])
    cuts = []
    for k in range(5):
        z = -0.3440 + 0.0345 * k
        for s in (-1, 1):
            cuts.append(_ar_side(rrect(z, z + 0.0250, -0.0155, -0.0035, 0.0058, n=6), s, 0.012, 0.05, "ak_blue"))
            cuts.append(_ar_side(rrect(z + 0.0080, z + 0.0270, 0.0110, 0.0215, 0.0050, n=6), s, 0.012, 0.05, "ak_blue"))
        cuts.append(top_plate(rrect(z, z + 0.0250, -0.0050, 0.0050, 0.0048, n=6), -0.05, -0.02, "ak_blue"))
    keep(carve(sheet, cuts), bevel=0.0006, seg=1, fine=0.0080, edge=0.14)
    for (z0, z1) in ((-0.3680, -0.3560), (-0.1760, -0.1620)):
        keep(bored(end_plate(wrap(0.0014), z0, z1, "ak_steel")), bevel=0.0018, seg=3, fine=0.0085, edge=0.7)
        for s in (-1, 1):
            _ar_pin(s * 0.0325, -0.0060, (z0 + z1) / 2, 0.0038, slot=s * 35)
    keep(end_plate(wrap(0.0009), -0.2472, -0.2408, "sg_scuff", holes=[wrap(-0.0010)]), bevel=0.0003, seg=1, fine=0.0085, edge=0.3)
    keep(side_plate(fillet([(-0.2488, 0.0455), (-0.2392, 0.0455), (-0.2392, 0.0530), (-0.2488, 0.0530)], [0, 0, 0.003, 0.003], 5), -0.0075, 0.0075, "sg_scuff"), bevel=0.0007, seg=2, fine=0.006, edge=0.5)
    scr = turned([(0.0, 0.0), (0.0, 0.0034), (-0.0105, 0.0034), (-0.0115, 0.0028), (-0.0115, 0.0)], (0, 0.0498, -0.2440), "ak_shine", "x", sides=6)
    keep(carve(scr, [obox("Cut", (-0.0117, 0.0498, -0.2440), (0.0012, 0.0005, 0.008), "sg_dark", pitch=25)]), fine=0.005, own=True)

    # ---- red dot: an open sight (keter, 2026-12-15: "lets try B"): two horns, nothing across the top
    section("Fixed_Optic")
    rail = _ar_side(fillet([(-0.004, -0.016), (0.074, -0.016), (0.074, 0.018), (0.066, 0.034), (0.004, 0.034), (-0.004, 0.018)], 0.006, 5), -1, 0.0216, 0.0285, "ak_optic")
    keep(carve(rail, [_ar_side(circle((z, 0.0125), 0.0065, 24), -1, 0.0262, 0.05, "sg_dark") for z in (0.016, 0.035, 0.054)]), bevel=0.0011, seg=2, fine=0.008)
    for z in (0.006, 0.064):
        _ar_pin(-0.0285, -0.006, z, 0.0050, slot=z * 800)
    keep(_ar_side(fillet([(0.018, -0.0080), (0.056, -0.0120), (0.056, -0.0055), (0.018, -0.0020)], 0.0025, 4), -1, 0.0275, 0.0312, "sg_scuff"), bevel=0.0008, seg=2, fine=0.007, edge=0.5, own=True)   # its throw lever
    for (a, b) in ((0.004, 0.026), (0.044, 0.064)):                  # two straps arching over the cover
        keep(arc_shell((0, 0.0300), 0.0213, 0.0278, 62, 186, a, b, "ak_optic", n=40), bevel=0.0014, seg=2, fine=0.008)
    w, yc, h = AR_WIN
    t = 0.0040
    keep(side_plate(fillet([(0.0, 0.0440), (0.0680, 0.0440), (0.0680, 0.0600), (0.0650, 0.0630), (0.0040, 0.0630), (0.0, 0.0590)], [0, 0, 0.002, 0.002, 0.003, 0.003], 4), -0.0135, 0.0135, "ak_optic"), bevel=0.0012, seg=2, fine=0.008)
    body = side_plate(fillet([(0.0060, 0.0600), (0.0655, 0.0600), (0.0655, 0.0740), (0.0600, 0.0800), (0.0600, 0.0880), (0.0500, 0.0880), (0.0360, 0.0800), (0.0060, 0.0735)],
                             [0.002, 0.002, 0.003, 0.004, 0.0015, 0.004, 0.010, 0.005], 6), -0.0118, 0.0118, "ak_optic")
    keep(carve(body, [_ar_side(rrect(0.0300, 0.0560, 0.0655, 0.0735, 0.0028), s, 0.0106, 0.05, "ak_optic") for s in (-1, 1)]), bevel=0.0014, seg=3, fine=0.008)
    # the yoke and both horns, cut from one block so nothing shows a seam
    top = yc + h + 0.0060
    yoke = end_plate(fillet([(-w - t, top), (-w - t, 0.0860), (-0.0105, 0.0715), (0.0105, 0.0715), (w + t, 0.0860), (w + t, top), (w, top), (w, yc - h), (-w, yc - h), (-w, top)],
                            [0, 0.009, 0.004, 0.004, 0.009, 0, 0, 0.0040, 0.0040, 0], 7), 0.0470, 0.0663, "ak_optic")
    back = fillet([(0.0800, 0.0850), (0.0663, 0.0850), (0.0656, 0.0990), (0.0600, 0.1170), (0.0598, 0.1400), (0.0800, 0.1400)], [0, 0, 0.020, 0.012, 0, 0], 8)      # the horns sweep in from behind
    front = fillet([(0.0300, 0.0800), (0.0472, 0.0800), (0.0480, 0.0960), (0.0548, 0.1170), (0.0552, 0.1400), (0.0300, 0.1400)], [0, 0, 0.020, 0.014, 0, 0], 8)      # and lean back from the front
    keep(carve(yoke, [side_plate(back, -0.05, 0.05, "ak_optic"), side_plate(front, -0.05, 0.05, "ak_optic")]), bevel=0.0015, seg=3, fine=0.0065, deg=38, edge=0.4)
    for s in (-1, 1):
        keep(_ar_side(rrect(0.0546, 0.0604, top - 0.0052, top + 0.0006, 0.0012), s, w - 0.0005, w + t + 0.0005, "ak_blue_lt"), bevel=0.0007, seg=2, fine=0.006)      # dipped in blue paint
        _ar_pin(s * (w + t), 0.0940, 0.0565, 0.0032, slot=30 * s)
        _ar_pin(s * 0.0106, 0.0695, 0.0430, 0.0026)
    keep(_ar_side(rrect(0.0490, 0.0652, 0.0992, 0.1052, 0.0006, n=2), 1, w - 0.0005, w + t + 0.0006, "sg_tape"), bevel=0.0004, seg=2, fine=0.006, edge=0.3)            # tape over a crack in the right horn
    keep(turned([(0.0100, 0.0)] + lip(0.0100, 0.0215, 0.0060, 0.0012) + [(0.0215, 0.0)], (0, 0.0680, 0.0200), "sg_scuff", "x", sides=64, mods=lambda i, k: 0.0005 if i % 4 < 2 else 0.0), p="SightDial", fine=0.006)
    for x in (-0.0055, 0.0055):                                      # rubber + and - buttons, facing you
        keep(turned([(0.0625, 0.0), (0.0625, 0.0033), (0.0661, 0.0033), (0.0671, 0.0026), (0.0672, 0.0)], (x, 0.0672, 0), "sg_rubber", "z", sides=22), fine=0.006, own=True)
    keep(end_plate(fillet([(-w - 0.0005, yc - h - 0.0005), (w + 0.0005, yc - h - 0.0005), (w + 0.0005, yc + h + 0.0005), (-w - 0.0005, yc + h + 0.0005)], [0.0040, 0.0040, 0.0010, 0.0010], 6),
                   AR_GLASS - 0.0015, AR_GLASS + 0.0015, "ak_glass"), p="Lens", fine=0.03)

    # ---- one magazine, tape round its lower half, its top rounds a part of their own (an empty one has none)
    at = _ar_magazine()
    for (t0, t1, gg, sl, sd) in ((0.112, 0.136, 0.0, 0.06, 1.0), (0.124, 0.146, 0.0009, -0.08, 5.0)):
        tw = [(t0, 0.0192 + gg, -0.0345 - gg, 0.0342 + gg, 0.008, 0.008), (t1, 0.0192 + gg, -0.0345 - gg, 0.0342 + gg, 0.008, 0.008)]
        keep(skin(tw, "sg_tape", step=0.005, ends=0.0008, frame=lambda x, y, t, sl=sl, sd=sd: at(x, y, t + sl * x + 0.0007 * noise.noise(Vector((x * 90, y * 90, sd))))), p="Mag", fine=0.009)
    _ar_rounds((0.0, -0.0262, -0.0755))

    # ---- pistol grip: cloth tape over steel, a cap with its screw
    section("Fixed_Grip")
    lean, ln = _ar_lean(Vector((0, -0.032, 0.056)), Vector((0, -0.1400, 0.0905)))
    st = [(0.0, 0.0185, -0.0190, 0.0230, 0.013, 0.010), (0.028, 0.0160, -0.0165, 0.0195, 0.012, 0.010), (0.065, 0.0172, -0.0200, 0.0190, 0.012, 0.011), (ln, 0.0188, -0.0205, 0.0230, 0.012, 0.012)]
    keep(skin(st, "ak_dark", step=0.005, ends=(0.002, 0.005), frame=lean), fine=0.010)
    keep(skin(st, "sg_cloth", step=0.0016, ends=0.0010, z0=0.030, z1=ln - 0.012, frame=lambda x, y, z: lean(x, y, z + 0.16 * y), grow=lambda z: 0.0020 if LITE else 0.0010 + 0.0015 * (((z + 0.002) / 0.0105) % 1.0)), fine=0.011)

    # ---- skeleton stock: a tang bolted into the receiver, weld beads, cut plate, wrapped comb, tire pad
    section("Fixed_Stock")
    keep(skin([(0.1240, 0.0165, -0.0365, 0.0235, 0.005, 0.005), (0.1470, 0.0150, -0.0345, 0.0225, 0.005, 0.005)], "ak_steel", step=0.006, ends=(0.001, 0.0025)), fine=0.008)
    for s in (-1, 1):
        for y in (0.0120, -0.0240):
            keep(turned([(s * 0.0120, 0.0), (s * 0.0120, 0.0052), (s * 0.0188, 0.0052), (s * 0.0198, 0.0042), (s * 0.0198, 0.0)], (0, y, 0.1385), "sg_scuff", "x", sides=6), bevel=0.0005, seg=1, fine=0.006, own=True)
        bead = [(s * 0.0160, -0.0340 + 0.0036 * k, 0.1285 + 0.0006 * math.sin(k * 2.1)) for k in range(16)]
        keep(rod(bead, [(0.0026 + 0.0007 * (k % 2), 0.0024 + 0.0006 * (k % 2)) for k in range(16)], "sg_scuff", sides=8, steps=2), fine=0.02, edge=0.3, own=True)
    o = fillet([(0.126, 0.0205), (0.300, 0.0190), (0.300, -0.1010), (0.272, -0.1010), (0.180, -0.0430), (0.126, -0.0320)], [0.003, 0.010, 0.010, 0.012, 0.030, 0.003], 7)
    h1 = fillet([(0.180, -0.0030), (0.278, -0.0040), (0.278, -0.0800), (0.199, -0.0290)], [0.010, 0.010, 0.010, 0.014], 7)
    keep(side_plate(o, -0.0085, 0.0085, "ak_blue", holes=[h1, circle((0.1620, -0.0090), 0.0095, 28)]), bevel=0.0024, seg=3, fine=0.0085, edge=0.8)
    comb = [(0.170, 0.0105, -0.0052, 0.0222, 0.009, 0.009), (0.290, 0.0105, -0.0062, 0.0192, 0.009, 0.009)]
    keep(skin(comb, "sg_cloth", step=0.0016, ends=0.0016, z0=0.190, z1=0.268, frame=lambda x, y, z: (x, y, z + 0.25 * x), grow=lambda z: 0.0026 if LITE else 0.0016 + 0.0018 * (((z + 0.002) / 0.0115) % 1.0)), fine=0.010)
    pad = skin([(0.2965, 0.0200, -0.1050, 0.0230, 0.012, 0.012), (0.3160, 0.0200, -0.1050, 0.0230, 0.012, 0.012)], "sg_rubber", step=0.006, ends=(0.0015, 0.004), n=10, en=7)
    tread = [obox("Cut", (s * 0.0110, -0.0930 + 0.0150 * k + (0.0075 if s > 0 else 0.0), 0.3168), (0.0125, 0.0022, 0.0036), "sg_rubber") for k in range(8) for s in (-1, 1)]
    keep(carve(pad, tread), bevel=0.0008, seg=1, fine=0.011, deg=40, edge=0.5)

    sights((0.0, AR_SIGHT, 0.07), (0.0, AR_SIGHT, AR_GLASS))
    muzzle(-0.578, 0.0)
    return pivots_of("ar")
