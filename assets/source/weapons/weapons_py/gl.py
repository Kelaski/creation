# The grenade launcher (keter, 2026-12-15: shape B, pipe launcher). Welded together from scrap: a red
# plate box with a patch riveted on, a drum made of six pipes between steel plates, two lengths of
# drain pipe bolted flange to flange for a barrel, a hammer handle in front and a shovel's D-handle for
# a stock. It fires tin cans packed with powder (grenade.py).
# References: creation-reference weapons/launcher (several real launchers; none is copied).
# What the game relies on stays put: the muzzle, the sight line, the drum's middle, its chambers and the
# hinge it swings out on (WeaponModel: CHAMBER_R, DRUM_HALF, DRUM_SWING), the grip.
COLORS.update({
    "gl_red": (0.62, 0.07, 0.045), "gl_red_lt": (0.80, 0.15, 0.08), "gl_red_dk": (0.33, 0.03, 0.025), "gl_haz": (0.90, 0.60, 0.05), "gl_haz_dk": (0.030, 0.029, 0.030), "gl_mark": (0.90, 0.60, 0.05),
    "gl_steel": (0.170, 0.175, 0.190), "gl_pipe": (0.095, 0.097, 0.108), "gl_blast": (0.105, 0.100, 0.102), "gl_soot": (0.030, 0.028, 0.030), "gl_temper": (0.115, 0.115, 0.215),
    "gl_patch": (0.33, 0.34, 0.35), "gl_can": (0.46, 0.47, 0.48), "gl_weld": (0.30, 0.29, 0.28), "gl_gasket": (0.045, 0.043, 0.042),
    "gl_wood": (0.40, 0.20, 0.075), "gl_wood_lt": (0.53, 0.30, 0.125), "gl_wood_dk": (0.22, 0.095, 0.035), "gl_grime": (0.12, 0.055, 0.025),
    "gl_strap": (0.17, 0.085, 0.04), "gl_strap_lt": (0.30, 0.175, 0.09),
})
METAL |= {"gl_steel", "gl_pipe", "gl_blast", "gl_soot", "gl_temper", "gl_patch", "gl_can", "gl_weld"}

# where hands work it (the front grip's tee, the drum's sides, the latch, the box's corners) and where water sits
HELD_GL = [(0.037, 0.046, 0.030), (-0.037, 0.046, 0.030), (0.0, 0.052, 0.030), (0.036, -0.046, 0.010), (-0.036, -0.046, 0.085), (0.030, 0.030, 0.112), (0.044, 0.0, -0.279), (-0.044, 0.0, -0.279), (0.0, -0.050, -0.279),
           (0.015, 0.092, -0.050), (-0.015, 0.092, -0.175)]
WET_GL = (-0.1700, -0.2140, -0.3240, -0.4480, 0.1120)      # flange, saddle, joint, reducer, handle socket


def _used(q):
    return q.edge * 1.3 + 0.7 * near(q.p, HELD_GL, 0.032) + 0.42 * grain(q.p, 44, 31.0, 20)


def _damp(q):
    return max(0.8 * max(0.0, 1.0 - min(abs(q.p[2] - z) for z in WET_GL) / 0.014), 1.1 * min(q.nook, 0.7))


def _stripes(q):
    """Hazard stripes running round the mouth, leaning."""
    a = math.atan2(q.p[1] - 0.02, q.p[0]) / (2 * math.pi)
    return 0.25 - abs((a * 8 + (q.p[2] + 0.49) * 16) % 1.0 - 0.5)


WEAR.update({
    "gl_red": [
        ("gl_red_lt", lambda q: 0.4 * q.n[1] + 0.55 * grain(q.p, 22, 5.0, 9) - 0.48),
        ("gl_red_dk", lambda q: 0.6 * grain(q.p, 30, 8.0, 8) + 0.9 * min(q.nook, 0.6) - 0.46),
        ("gl_red_dk", lambda q: _used(q) - 0.70),
        ("sg_scuff", lambda q: _used(q) - 0.78),
        ("sg_rust", lambda q: _used(q) + 0.3 * grain(q.p, 110, 9, 16) - 1.08),
    ],
    "gl_haz": [("gl_haz_dk", lambda q: 3.0 * _stripes(q)), ("sg_scuff", lambda q: q.edge * 1.1 + 0.55 * grain(q.p, 46, 12, 30) - 0.74)],
    "gl_mark": [("sg_scuff", lambda q: q.edge * 1.0 + 0.6 * grain(q.p, 60, 12, 30) - 0.70)],
    "gl_steel": [("sg_scuff", lambda q: _used(q) - 0.62), ("sg_bare", lambda q: q.edge * 1.6 + 0.36 * grain(q.p, 80, 13, 44) - 1.02), ("sg_rust", lambda q: _damp(q) * 0.95 + 0.45 * grain(q.p, 40, 6, 30) - 0.66)],
    "gl_pipe": [("sg_scuff", lambda q: 0.7 * near(q.p, HELD_GL, 0.045) + 0.5 * grain(q.p, 52, 3, 16) + q.edge - 0.64), ("sg_rust", lambda q: _damp(q) + 0.5 * grain(q.p, 38, 6, 20) - 0.72)],
    # drain pipe: heat-tinted by the breech, rusting in the middle, sooty round the mouth
    "gl_blast": [("gl_temper", lambda q: 0.45 * grain(q.p, 26, 2, 20) + 0.55 - abs(q.p[2] + 0.255) / 0.045), ("sg_rust", lambda q: _damp(q) * 0.9 + 0.85 * grain(q.p, 30, 4, 14) - 0.66),
                 ("sg_scuff", lambda q: q.edge * 1.2 + 0.45 * grain(q.p, 60, 3, 26) - 0.70), ("gl_soot", lambda q: (-0.497 - q.p[2]) * 34 + 0.5 * grain(q.p, 40, 15, 24))],
    "gl_patch": [("sg_bare", lambda q: q.edge * 1.2 + 0.5 * grain(q.p, 50, 4, 24) - 0.60), ("sg_rust", lambda q: _damp(q) + 0.7 * grain(q.p, 34, 9, 18) - 0.66)],
    "gl_can": [("sg_bare", lambda q: q.edge * 1.2 + 0.5 * grain(q.p, 90, 4) - 0.50), ("sg_rust", lambda q: 0.9 * grain(q.p, 70, 9) - 0.60)],
    "gl_weld": [("sg_rust", lambda q: 0.9 * grain(q.p, 60, 4, 50) - 0.30)],
    "gl_wood": [("gl_wood_lt", lambda q: 0.8 * grain((q.p[0], q.p[1], q.p[2]), 58, 3, 12) - 0.20), ("gl_wood_dk", lambda q: 0.9 * grain(q.p, 72, 14, 12) - 0.40),
                ("gl_grime", lambda q: 0.55 * grain(q.p, 40, 19, 20) + 1.0 * min(q.nook, 0.7) - 0.52)],
    "gl_strap": [("gl_strap_lt", lambda q: q.edge * 0.9 + 0.6 * grain(q.p, 80, 8) - 0.5)],
})

PART_INFO["gl"] = {
    "Drum": ((0.0, -0.022, -0.070), "spins 60 degrees a shot about its axle; swings out to the left with the crane, 60 degrees about the hinge pin", True),
    "Round": ((0.0, 0.0, 0.0), "the can a reload pushes into the top chamber; hidden at rest", True),
    "Can": ((0.0, 0.0, 0.0), "the ends of a can seated in its chamber (the pipe hides the rest); the game draws one in every loaded chamber (WeaponModel.CANS)", True),
    "Loader": ((0.0, 0.0, 0.0), "the cog plate that carries six cans into an empty drum; hidden at rest", True),
    "Crane": ((-0.070, -0.075, -0.070), "the arm the drum turns on; swings out with it, 60 degrees about the hinge pin", True),
    "Latch": ((0.0, 0.0530, 0.0280), "slides back 8 mm to let the drum swing out", False),
    "Trigger": ((0.0, -0.0500, 0.0560), "tips back about its top (-12 degrees on x)", False),
    "RearSight": ((0.0, 0.1090, -0.1300), "folds down backward about its pin (90 degrees on x)", False),
    "SpareCan": ((0.0365, 0.0020, 0.1990), "slides back out of its two straps", False),
    "Fixed_Frame": (None, "the welded box with its patch plates, weld beads and trigger guard", False),
    "Fixed_TopRails": (None, "the two pipes over the drum with their clamps and the rear sight's bracket", False),
    "Fixed_Barrel": (None, "two lengths of drain pipe with flanges, clamps, hinge arm and front sight", False),
    "Fixed_FrontGrip": (None, "the hammer handle in its steel tee", False),
    "Fixed_Grip": (None, "the wooden grip wrapped in tape", False),
    "Fixed_Stock": (None, "the shovel handle with its D-grip, steel socket and the spare can's straps", False),
}
GDY, GF, GB, GBB = -0.022, -0.1430, -0.0010, 0.02       # the drum's axle height, front and back; the barrel's height
RAIL_Y = 0.083                                          # the top rails clear the drum as it swings out


def _cham():
    return [(0.042 * math.cos(math.pi / 6 + k * math.pi / 3), GDY + 0.042 * math.sin(math.pi / 6 + k * math.pi / 3)) for k in range(6)]


def _band(z0, z1, r_in, r_out, mk, c=(0, 0.02), e=0.002, sides=44, fine=0.018, p=None, edge=1.0, n=3):
    """A collar or flange, open right through."""
    keep(ring([(z0, r_in)] + lip(z0, z1, r_out, e, n) + [(z1, r_in), (z0, r_in)], (c[0], c[1], 0), mk, sides=sides), p=p, fine=fine, edge=edge)


def _hex(x, y, z0, z1, r, sides=6, mk="sg_scuff", own=False):
    s = 1 if z1 > z0 else -1
    keep(turned([(z0, 0.0), (z0, r), (z1 - s * 0.0007, r), (z1, r - 0.0009), (z1, 0.0)], (x, y, 0), mk, sides=sides), fine=0.012, own=own)


def _bead(pts, w=0.0026, p=None):
    """A lumpy weld bead along a line."""
    out = []
    for a, b in zip(pts, pts[1:]):
        a, b = Vector(a), Vector(b)
        n = max(1, int((b - a).length / 0.0028))
        out += [a.lerp(b, k / n) for k in range(n)]
    out.append(Vector(pts[-1]))
    keep(rod([tuple(q) for q in out], [(w * (1.0 + 0.28 * math.sin(k * 2.1)), w * (1.0 + 0.28 * math.sin(k * 2.1))) for k in range(len(out))], "gl_weld", sides=6, steps=1), p=p, fine=0.03, own=True)


def _can(c, z0, z1, r, p):
    """One tin can grenade about (x, y) = c from its lid z0 to its base z1: rolled rims, ribs, a red
    paper band, a brass pipe plug for a nose."""
    x, y = c
    n = 24
    e = r * 0.06
    prof = [(z0 + e, 0.0), (z0 + e, r * 0.86), (z0, r * 0.92), (z0 + e * 0.6, r), (z0 + e * 2.2, r), (z0 + e * 2.8, r * 0.95)]
    if not LITE:
        for k in range(1, 8):
            z = z0 + (z1 - z0) * (0.10 + 0.18 * k / 8)
            prof.append((z, r * (0.95 - 0.018 * (1 - math.cos(math.pi * k)) / 2)))
    prof += [(z1 - e * 2.8, r * 0.95), (z1 - e * 2.2, r), (z1 - e * 0.6, r), (z1, r * 0.92), (z1 - e, r * 0.86), (z1 - e, 0.0)]
    keep(turned(prof, (x, y, 0), "gl_can", sides=n), p=p, fine=0.009)
    L = z1 - z0
    keep(turned([(z0 + L * 0.36, 0.0), (z0 + L * 0.36, r * 0.975), (z0 + L * 0.70, r * 0.975), (z0 + L * 0.70, 0.0)], (x, y, 0), "gl_red", sides=n), p=p, fine=0.010, edge=0.3)
    keep(turned([(z0 + e * 1.5, 0.0), (z0 + e * 1.5, r * 0.42), (z0 - r * 0.10, r * 0.40), (z0 - r * 0.16, r * 0.32), (z0 - r * 0.16, 0.0)], (x, y, 0), "sg_brass", sides=12), p=p, fine=0.006)
    keep(turned([(z1 - e * 1.5, 0.0), (z1 - e * 1.5, r * 0.30), (z1 + r * 0.14, r * 0.28), (z1 + r * 0.14, 0.0)], (x, y, 0), "sg_dark", sides=12), p=p, fine=0.006)


def gl():
    BY, DY = GBB, GDY
    # ---- frame: plate welded into a box, its corners left square, a patch riveted over a hole
    section("Fixed_Frame")
    st = [(0.0045, 0.0370, -0.052, 0.050, 0.006, 0.006), (0.085, 0.0370, -0.052, 0.050, 0.006, 0.006), (0.118, 0.0290, -0.045, 0.038, 0.006, 0.006)]
    box = skin(st, "gl_red", step=0.010, ends=(0.0015, 0.003))
    slot = [top_plate(rrect(0.0395, 0.0775, -0.0062, 0.0062, 0.003, n=3), -0.07, -0.040, "sg_dark")]                      # the trigger's slot
    keep(carve(box, slot), bevel=0.0008, seg=1, fine=0.006 if LITE else 0.014, deg=50, edge=0.8)
    for s in (-1, 1):
        o = fillet([(0.014, 0.034), (0.078, 0.034), (0.084, -0.006), (0.020, -0.012)], 0.006, 4) if s > 0 else fillet([(0.026, 0.030), (0.070, 0.036), (0.076, 0.002), (0.030, -0.010)], 0.005, 4)
        keep(side_plate(o, min(s * 0.0362, s * 0.0404), max(s * 0.0362, s * 0.0404), "gl_patch"), bevel=0.0012, seg=2, fine=0.013)
        for (y, z) in (((0.027, 0.021), (0.027, 0.071), (-0.002, 0.076), (-0.005, 0.027)) if s > 0 else ((0.024, 0.032), (0.029, 0.064), (0.006, 0.069), (-0.003, 0.036))):
            keep(turned([(s * 0.0396, 0.0), (s * 0.0396, 0.0040), (s * 0.0418, 0.0035), (s * 0.0427, 0.0020), (s * 0.0430, 0.0)], (0, y, z), "sg_scuff", "x", sides=14), fine=0.004)
        _bead([(s * 0.0345, 0.0485, 0.010), (s * 0.0345, 0.0485, 0.084), (s * 0.0268, 0.0370, 0.1155)])                  # the box's seams
        _bead([(s * 0.0345, -0.0505, 0.010), (s * 0.0345, -0.0505, 0.084), (s * 0.0268, -0.0440, 0.1155)])
        _pin(s * 0.0368, -0.034, 0.024, 0.0050, slot=35 * s)
        _pin(s * 0.0368, -0.034, 0.072, 0.0050, slot=-20 * s)
    _bead([(-0.030, 0.0490, 0.0865), (0.0, 0.0500, 0.0865), (0.030, 0.0490, 0.0865)])
    guard = fillet([(0.030, -0.046), (0.098, -0.046), (0.098, -0.072), (0.085, -0.084), (0.042, -0.084), (0.030, -0.070)], [0, 0, 0, 0.012, 0.022, 0.018], 8)
    hole = fillet([(0.035, -0.0535), (0.083, -0.0535), (0.083, -0.071), (0.078, -0.0792), (0.044, -0.0792), (0.035, -0.068)], [0.004, 0.004, 0.008, 0.008, 0.018, 0.014], 8)
    keep(side_plate(guard, -0.0060, 0.0060, "gl_steel", holes=[hole]), bevel=0.0011, seg=2, fine=0.008, edge=0.5)
    keep(rod([(0, -0.045, 0.056), (0, -0.055, 0.058), (0, -0.064, 0.057), (0, -0.0725, 0.052)], [(0.0042, 0.0046), (0.0042, 0.0040), (0.0040, 0.0030), (0.0036, 0.0022)], "sg_bare"), p="Trigger", fine=0.02)
    # the hinge's rear knuckle, and the latch that holds the drum shut
    keep(end_plate(round_hull([(-0.012, -0.020, 0.030), (-0.070, -0.075, 0.0150)], 44), 0.0036, 0.0185, "gl_steel"), bevel=0.002, seg=2, fine=0.009)
    lt = side_plate(fillet([(-0.0060, 0.0496), (0.0400, 0.0496), (0.0400, 0.0530), (0.0360, 0.0590), (0.0240, 0.0590), (0.0180, 0.0535), (-0.0060, 0.0525)], [0, 0, 0.001, 0.003, 0.003, 0.003, 0.0012], 4), -0.0085, 0.0085, "sg_scuff")
    keep(carve(lt, [obox("Cut", (0, 0.0594, 0.0262 + 0.0030 * k), (0.02, 0.0011, 0.0008), "sg_dark") for k in range(4)]), p="Latch", bevel=0.0008, seg=2, fine=0.006)

    # ---- two pipes over the drum, clamped together, high enough for the drum to swing out under them
    section("Fixed_TopRails")
    for s in (-1, 1):
        keep(rod([(s * 0.0150, 0.030, 0.096), (s * 0.0150, 0.062, 0.084), (s * 0.0150, RAIL_Y, 0.052), (s * 0.0150, RAIL_Y, 0.010), (s * 0.0150, RAIL_Y, -0.100), (s * 0.0150, RAIL_Y, -0.232)], (0.0092, 0.0092), "gl_pipe", sides=18, steps=3), fine=0.017)
        keep(ring([(-0.2350, 0.0055)] + lip(-0.2350, -0.2260, 0.0106, 0.0015) + [(-0.2260, 0.0055), (-0.2350, 0.0055)], (s * 0.0150, RAIL_Y, 0), "gl_red", sides=24), fine=0.008)
    for z in (-0.090, 0.018):
        keep(end_plate(round_hull([(-0.0150, RAIL_Y, 0.0114), (0.0150, RAIL_Y, 0.0114)], 40), z - 0.0065, z + 0.0065, "gl_steel"), bevel=0.0018, seg=2, fine=0.013)
        keep(turned(lip(RAIL_Y + 0.0080, RAIL_Y + 0.0148, 0.0052, 0.0010), (0, 0, z), "sg_scuff", "y", sides=6), fine=0.005)
    saddle = end_plate(round_hull([(0, BY, 0.0455), (-0.0150, RAIL_Y, 0.0125), (0.0150, RAIL_Y, 0.0125)], 56), -0.2210, -0.2070, "gl_steel")
    keep(carve(saddle, [tube("Cut", (0, BY, -0.3), (0, BY, -0.1), 0.0398, "sg_dark", sides=few(36, 16))]), bevel=0.0022, seg=2, fine=0.013)
    # the rear sight: a notched leaf on a bent bracket
    for s in (-1, 1):
        keep(side_plate(fillet([(-0.1530, 0.0800), (-0.1070, 0.0800), (-0.1190, 0.1140), (-0.1410, 0.1140)], [0, 0, 0.005, 0.005], 4), min(s * 0.0130, s * 0.0168), max(s * 0.0130, s * 0.0168), "gl_steel"), bevel=0.0010, seg=2, fine=0.012)
    keep(top_plate(rrect(-0.1530, -0.1070, -0.0168, 0.0168, 0.003, n=3), 0.0900, 0.0945, "gl_pipe"), bevel=0.0010, seg=2, fine=0.007)
    for z in (-0.1140, -0.1460):
        for s in (-1, 1):
            keep(turned([(0.0942, 0.0), (0.0942, 0.0030), (0.0956, 0.0027), (0.0961, 0.0014), (0.0962, 0.0)], (s * 0.0080, 0, z), "sg_scuff", "y", sides=12), fine=0.004)
    keep(turned(lip(-0.0200, 0.0200, 0.0032, 0.0008), (0, 0.1090, -0.130), "sg_scuff", "x", sides=14), fine=0.006)
    leaf = [(-0.0122, 0.1035), (0.0122, 0.1035), (0.0122, 0.1335), (0.0110, 0.1345), (0.0082, 0.1345)] + [(0.0072 * math.cos(math.radians(a)), 0.1305 + 0.0072 * math.sin(math.radians(a))) for a in range(0, -181, -20)] + [(-0.0082, 0.1345), (-0.0110, 0.1345), (-0.0122, 0.1335)]
    keep(end_plate(leaf, -0.1335, -0.1265, "gl_pipe"), p="RearSight", bevel=0.0010, seg=2, fine=0.005)

    # ---- barrel: two lengths of drain pipe bolted flange to flange, a reducer welded on for a mouth
    section("Fixed_Barrel")
    R = 0.0325
    prof = [(-0.1516, R), (-0.1516, 0.0410), (-0.300, 0.0410), (-0.440, 0.0405), (-0.448, 0.0420), (-0.456, 0.0470), (-0.464, 0.0500), (-0.514, 0.0500), (-0.5185, 0.0485), (-0.52, 0.0450), (-0.5195, 0.0370), (-0.5185, 0.0340), (-0.516, R),
            (-0.470, R), (-0.420, R), (-0.340, R), (-0.250, R), (-0.1516, R)]
    keep(ring(prof, (0, BY, 0), "gl_blast", sides=48), fine=0.021, edge=0.5)
    HOLLOWS.append((0.0, BY, R, -0.52, -0.153))
    arm = end_plate(round_hull([(0.0, BY, 0.0500), (-0.070, -0.075, 0.0150)], 52), -0.1640, -0.1525, "gl_steel")          # the hinge's front knuckle
    keep(carve(arm, [tube("Cut", (0, BY, -0.2), (0, BY, -0.1), 0.0398, "sg_dark", sides=few(36, 16))]), bevel=0.0018, seg=2, fine=0.017)
    _band(-0.1755, -0.1640, 0.0398, 0.0560, "gl_red")
    _band(-0.3225, -0.3115, 0.0398, 0.0590, "gl_steel")
    _band(-0.3260, -0.3220, 0.0398, 0.0574, "gl_gasket", e=0.0010, fine=0.012)
    _band(-0.3365, -0.3255, 0.0398, 0.0590, "gl_red")
    for k in range(6):
        a = 2 * math.pi * (k + 0.5) / 6
        x, y = 0.0500 * math.cos(a), BY + 0.0500 * math.sin(a)
        _hex(x, y, -0.3400, -0.3452, 0.0034, 12, own=True)      # thread, nut, head
        _hex(x, y, -0.3355, -0.3415, 0.0064)
        _hex(x, y, -0.3125, -0.3068, 0.0064)
        a += math.pi / 6
        _hex(0.0490 * math.cos(a), BY + 0.0490 * math.sin(a), -0.1745, -0.1800, 0.0056)
    for z in (-0.2440, -0.3590):        # weld beads where the pipes meet their fittings
        _band(z - 0.0016 if z < -0.3 else -0.2440, z + 0.0016 if z < -0.3 else -0.2340, 0.0398, 0.0426, "gl_weld" if z < -0.3 else "sg_bare", e=0.0008, fine=0.012)
    keep(turned(lip(-0.0085, 0.0085, 0.0048, 0.001), (0.0, BY + 0.0458, -0.2390), "sg_scuff", "x", sides=14), fine=0.006)      # the hose clamp's screw
    keep(ring([(-0.4510, 0.0405)] + [(-0.4510 + 0.0060 * k / 6, 0.0408 + 0.0026 * math.sin(math.pi * k / 6)) for k in range(1, 6)] + [(-0.4450, 0.0405), (-0.4510, 0.0405)], (0, BY, 0), "gl_weld", sides=48,
              mods=lambda i, k: 0.0007 * math.sin(i * math.pi / 2) if 1 < k < 6 else 0.0), fine=0.020)
    keep(ring([(-0.5070, 0.0490), (-0.5070, 0.0510), (-0.5064, 0.0515), (-0.4726, 0.0515), (-0.4720, 0.0510), (-0.4720, 0.0490), (-0.5070, 0.0490)], (0, BY, 0), "gl_haz", sides=48), fine=0.0025 if LITE else 0.011, edge=0.4)
    # the front sight: a bolt for a post on a clamp, two bent ears round the bead
    _band(-0.4340, -0.4220, 0.0398, 0.0428, "sg_bare", e=0.0008, fine=0.012)
    keep(side_plate(fillet([(-0.4410, 0.0590), (-0.4100, 0.0590), (-0.4200, 0.112), (-0.4390, 0.112)], [0, 0, 0.004, 0.004], 4), -0.0065, 0.0065, "gl_steel"), bevel=0.0015, seg=2, fine=0.008)
    for s in (-1, 1):
        keep(rod([(s * 0.0050, 0.108, -0.4300), (s * 0.0115, 0.114, -0.4300), (s * 0.0135, 0.126, -0.4300), (s * 0.0105, 0.137, -0.4300)], [(0.0022, 0.0055)] * 4, "gl_steel", sides=12), fine=0.009)
    keep(turned([(0.110, 0.0), (0.110, 0.0030), (0.1262, 0.0024), (0.1268, 0.0030), (0.1290, 0.0039), (0.1312, 0.0037), (0.1330, 0.0022), (0.1336, 0.0)], (0, 0, -0.4350), "sg_bead", "y", sides=16), fine=0.005)
    # the hinge pin, a nut on each end
    keep(turned(lip(-0.1700, 0.0245, 0.0082, 0.0015), (-0.070, -0.075, 0), "sg_scuff", sides=20), fine=0.012)
    _hex(-0.070, -0.075, -0.1635, -0.1705, 0.0125)
    _hex(-0.070, -0.075, 0.0180, 0.0250, 0.0125)

    # ---- front grip: a hammer handle wedged into a steel tee
    section("Fixed_FrontGrip")
    tee = end_plate(round_hull([(0, BY, 0.0455), (0, -0.030, 0.020)], 48), -0.2960, -0.2620, "gl_steel")
    keep(carve(tee, [tube("Cut", (0, BY, -0.4), (0, BY, -0.2), 0.0398, "sg_dark", sides=few(36, 16))]), bevel=0.0025, seg=2, fine=0.013)
    for s in (-1, 1):
        keep(turned(lip(s * 0.0185, s * 0.0262, 0.0062, 0.0010), (0, -0.036, -0.279), "sg_scuff", "x", sides=6), fine=0.005)
    h = [(0.0, 0.0150, -0.0165, 0.0165, 0.012, 0.012), (0.022, 0.0165, -0.0190, 0.0190, 0.014, 0.014), (0.055, 0.0175, -0.0215, 0.0205, 0.015, 0.015), (0.082, 0.0160, -0.0190, 0.0190, 0.014, 0.014), (0.104, 0.0190, -0.0220, 0.0220, 0.016, 0.016)]
    keep(skin(h, "gl_wood", step=0.0055, ends=(0.001, 0.007), frame=lambda x, y, t: (x, -0.040 - t, -0.279 + y - 0.05 * t)), fine=0.010)
    keep(skin(h, "gl_strap", step=0.0020, ends=0.0008, z0=0.026, z1=0.074, frame=lambda x, y, t: (x, -0.040 - t - 0.16 * y, -0.279 + y - 0.05 * t), grow=lambda z: 0.0008 + 0.0014 * (((z + 0.003) / 0.0120) % 1.0)), fine=0.011)

    # ---- the grip: wood, wrapped in tape
    section("Fixed_Grip")
    G0, G1 = Vector((0, -0.030, 0.098)), Vector((0, -0.134, 0.130))
    ax = (G1 - G0).normalized()
    fw = Vector((0, ax.z, -ax.y))

    def at(x, y, t):
        q = G0 + ax * t + fw * y
        return (x, q.y, q.z)
    ln = (G1 - G0).length
    gst = [(0.0, 0.0205, -0.0215, 0.0190, 0.014, 0.012), (0.032, 0.0180, -0.0180, 0.0210, 0.014, 0.012), (0.064, 0.0192, -0.0210, 0.0200, 0.014, 0.013), (ln, 0.0212, -0.0225, 0.0250, 0.014, 0.013)]
    keep(skin(gst, "gl_wood", step=0.006, ends=(0.002, 0.006), frame=at), fine=0.011)
    keep(skin(gst, "sg_tape", step=0.0020, ends=0.0010, z0=0.034, z1=ln - 0.012, frame=lambda x, y, z: at(x, y, z + 0.16 * y), grow=lambda z: 0.0010 + 0.0015 * (((z + 0.002) / 0.0105) % 1.0)), fine=0.011)

    # ---- stock: a shovel's handle, D-grip and all
    section("Fixed_Stock")
    keep(rod([(0, 0.010, 0.105), (0, 0.008, 0.160), (0, -0.002, 0.215), (0, -0.014, 0.252)], [(0.0165, 0.0165), (0.0160, 0.0160), (0.0150, 0.0150), (0.0165, 0.0150)], "gl_wood", sides=24), fine=0.014)
    _band(0.1120, 0.1500, 0.0145, 0.0205, "gl_steel", c=(0, 0.0095), sides=32)
    _band(0.1120, 0.1185, 0.0150, 0.0250, "gl_steel", c=(0, 0.0095), sides=32)
    for s in (-1, 1):
        keep(turned([(s * 0.0185, 0.0), (s * 0.0185, 0.0048), (s * 0.0212, 0.0044), (s * 0.0224, 0.0024), (s * 0.0227, 0.0)], (0, 0.0095, 0.1370), "sg_scuff", "x", sides=14), fine=0.004)
    thin = [(0.0150, 0.0130), (0.0110, 0.0095), (0.0100, 0.0090), (0.0110, 0.0095)]
    keep(rod([(0, -0.014, 0.246), (0, 0.016, 0.262), (0, 0.036, 0.284), (0, 0.042, 0.306)], thin, "gl_red", sides=16), fine=0.012)
    keep(rod([(0, -0.014, 0.246), (0, -0.048, 0.258), (0, -0.074, 0.280), (0, -0.084, 0.302)], thin, "gl_red", sides=16), fine=0.012)
    keep(rod([(0, 0.060, 0.306), (0, 0.020, 0.304), (0, -0.021, 0.303), (0, -0.062, 0.302), (0, -0.102, 0.300)], [(0.0170, 0.0120), (0.0200, 0.0135), (0.0205, 0.0140), (0.0200, 0.0135), (0.0170, 0.0120)], "gl_wood", sides=24), fine=0.014)
    for (y, z) in ((0.0415, 0.3055), (-0.0835, 0.3015)):        # ferrules over the wood's ends
        keep(turned([(y - 0.0085, 0.0)] + lip(y - 0.0085, y + 0.0085, 0.0200, 0.0015) + [(y + 0.0085, 0.0)], (0, 0, z), "gl_steel", "y", sides=28), fine=0.013)
        for s in (-1, 1):
            keep(turned([(s * 0.0185, 0.0), (s * 0.0185, 0.0036), (s * 0.0212, 0.0030), (s * 0.0218, 0.0)], (0, y, z), "sg_scuff", "x", sides=12), fine=0.004, own=True)
    # a spare can in two leather straps on the right
    _can((0.0365, 0.0020), 0.1640, 0.2340, 0.0165, "SpareCan")
    for (z, y0) in ((0.1800, 0.0055), (0.2160, -0.0020)):
        out = round_hull([(0.0365, 0.0020, 0.0186), (0.0, y0, 0.0180)], 48)
        keep(end_plate(out, z - 0.0060, z + 0.0060, "gl_strap", holes=[circle((0.0365, 0.0020), 0.0156, few(30, 14))]), bevel=0.0008, seg=1, fine=0.010)

    # ---- drum: six pipes between two plates, welded to an axle; it spins, so it is the same all round
    for (z0, z1, r, mk) in ((GF, GF + 0.0100, 0.0255, "gl_steel"), (GB - 0.0100, GB, 0.0255, "gl_steel"), (-0.0755, -0.0665, 0.0232, "gl_steel")):
        cut = [tube("Cut", (x, y, -0.2), (x, y, 0.1), 0.0192, "sg_dark", sides=few(26, 10)) for (x, y) in _cham()]
        keep(carve(end_plate(round_hull([(x, y, r) for (x, y) in _cham()], 66), z0, z1, mk), cut), p="Drum", bevel=0.0013, seg=2, fine=0.017, deg=40)
    for k, (x, y) in enumerate(_cham()):
        keep(ring([(GF - 0.0012, 0.0188), (GF - 0.0012, 0.0204), (GF + 0.003, 0.0209), (GB - 0.003, 0.0209), (GB + 0.0004, 0.0204), (GB + 0.0004, 0.0188), (GF - 0.0012, 0.0188)], (x, y, 0), "gl_red", sides=28), p="Drum", fine=0.0075 if LITE else 0.017, edge=0.12)
        if not LITE:
            for z in (GF + 0.0112, GB - 0.0112):            # weld beads at both plates
                _band(z - 0.0014, z + 0.0014, 0.0205, 0.0228, "gl_weld", c=(x, y), e=0.0012, sides=18, fine=0.03, p="Drum", n=1)
        # the chambers are open right through: the game seats its cans in them (WeaponModel.CANS)
    # chamber one wears a yellow band, so each step reads
    x, y = _cham()[1]
    _band(-0.0460, -0.0340, 0.0206, 0.0219, "gl_mark", c=(x, y), e=0.0005, sides=28, fine=0.010, p="Drum")
    keep(turned(lip(GF - 0.0005, GB + 0.0010, 0.0150, 0.0015), (0, DY, 0), "sg_scuff", sides=22), p="Drum", fine=0.04)
    keep(turned([(GB - 0.001, 0.0)] + lip(GB - 0.001, GB + 0.0032, 0.0108, 0.0008) + [(GB + 0.0032, 0.0)], (0, DY, 0), "sg_bare", sides=6), p="Drum", fine=0.006)

    # ---- crane: the arm that carries the drum's axle, on a sleeve round the hinge pin
    pl = end_plate(round_hull([(0, DY, 0.0110), (-0.070, -0.075, 0.0128)], 40), -0.1512, -0.1448, "sg_scuff")
    keep(carve(pl, [tube("Cut", (-0.070, -0.075, -0.2), (-0.070, -0.075, 0.1), 0.0092, "sg_dark", sides=few(20, 10))]), p="Crane", bevel=0.0012, seg=2, fine=0.010)
    _band(-0.1500, 0.0026, 0.0092, 0.0126, "gl_steel", c=(-0.070, -0.075), e=0.0012, sides=20, fine=0.030, p="Crane")
    keep(turned([(-0.1460, 0.0), (-0.1460, 0.0080), (-0.1380, 0.0080), (-0.1380, 0.0)], (0, DY, 0), "sg_bare", sides=18), p="Crane", fine=0.008)
    _bead([(-0.0585, -0.0660, -0.1440), (-0.0600, -0.0655, -0.1400)], 0.0030, p="Crane")

    # ---- the can a reload pushes in (hidden at rest), nose to -z
    _can((0, 0), -0.0420, 0.0360, 0.0176, "Round")
    # ---- the plate that brings six at once (hidden at rest): a cog off some machine with a bent bar
    # welded on to hold it by. Its face lies on the cans' bases; the bar comes back at you.
    cog = []
    for i in range(30):
        a = 2 * math.pi * i / 30
        r = 0.0565 + 0.0075 * max(-1.0, min(1.0, 2.2 * math.cos(6 * a - math.pi)))
        cog.append((r * math.cos(a), r * math.sin(a)))
    keep(end_plate(cog, 0.0, 0.0055, "gl_steel"), p="Loader", bevel=0.0 if LITE else 0.0012, seg=1, fine=0.2)
    keep(rod([(0.0, -0.030, 0.0030), (0.0, -0.030, 0.0300), (0.0, -0.022, 0.0430), (0.0, 0.0, 0.0470), (0.0, 0.022, 0.0430), (0.0, 0.030, 0.0300), (0.0, 0.030, 0.0030)], (0.0048, 0.0048), "gl_haz", sides=8, steps=2), p="Loader", fine=0.2)
    # its two ends again, for the cans already seated in the drum
    f, b, cr = -0.0420, 0.0360, 0.0187
    for (h, t) in ((f, 1), (b, -1)):
        keep(turned([(h + t * 0.0012, 0.0), (h + t * 0.0012, cr * 0.84), (h, cr * 0.90), (h + t * 0.0008, cr), (h + t * 0.0090, cr), (h + t * 0.0090, 0.0)], (0, 0, 0), "gl_can", sides=20), p="Can", fine=0.03)
    keep(turned([(f + 0.0020, 0.0), (f + 0.0020, 0.0080), (f - 0.0018, 0.0075), (f - 0.0028, 0.0058), (f - 0.0028, 0.0)], (0, 0, 0), "sg_brass", sides=12), p="Can", fine=0.008)
    keep(turned([(b - 0.0020, 0.0), (b - 0.0020, 0.0060), (b + 0.0006, 0.0054), (b + 0.0006, 0.0)], (0, 0, 0), "sg_dark", sides=12), p="Can", fine=0.008)
    sights((0.0, 0.13, -0.13), (0.0, 0.13, -0.435))
    empty("DrumHinge", (-0.07, -0.075, -0.07))
    muzzle(-0.52, BY)
    return pivots_of("gl")
