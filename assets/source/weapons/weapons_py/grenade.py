# The launcher's grenade in flight (keter, 2026-12-15, with launcher B): a tin can packed with powder.
# Ribbed tin with rolled rims, a lid held on by six bolts, a brass pipe plug for a nose, a red paper
# label with a warning mark on both sides, two turns of duct tape and a fuse burning down at the back.
# It points along -z; one model for everyone (ONE_SIZE), light enough for a sky full of them.
COLORS.update({"gr_tin": (0.46, 0.47, 0.48), "gr_lid": (0.36, 0.37, 0.385), "gr_label": (0.66, 0.075, 0.045), "gr_paper": (0.82, 0.76, 0.60), "gr_ink": (0.045, 0.040, 0.038), "gr_label_dk": (0.38, 0.035, 0.025), "gr_char": (0.035, 0.030, 0.030), "gr_fuse": (0.46, 0.38, 0.24)})
METAL |= {"gr_tin", "gr_lid"}


def _mark(q):
    """(across, along) the warning mark on the side of the can q is on, in can radii."""
    a = math.atan2(q.p[1], abs(q.p[0]))
    return a, q.p[2] / 0.1


def _disc(q):
    a, b = _mark(q)
    return 0.38 - math.hypot(a, b)


def _cross(q):
    a, b = _mark(q)
    u, v = (a + b) * 0.7071, (a - b) * 0.7071
    return min(0.27 - max(abs(u), abs(v)), 0.072 - min(abs(u), abs(v)))


WEAR.update({
    "gr_tin": [("sg_bare", lambda q: q.edge * 0.9 + 0.5 * grain(q.p, 16, 4) - 0.50), ("sg_rust", lambda q: 0.9 * grain(q.p, 13, 9) + 0.5 * min(q.nook, 0.6) - 0.62)],
    "gr_lid": [("sg_bare", lambda q: q.edge * 0.9 + 0.5 * grain(q.p, 18, 4) - 0.52), ("sg_rust", lambda q: 0.8 * grain(q.p, 15, 2) + 1.0 * min(q.nook, 0.6) - 0.62)],
    "gr_label": [("gr_label_dk", lambda q: 0.8 * grain(q.p, 12, 7) - 0.46), ("gr_paper", lambda q: 4.0 * _disc(q)), ("gr_ink", lambda q: 4.0 * _cross(q)), ("gr_paper", lambda q: 4.0 * (abs(q.p[2]) - 0.0415)),
                 ("gr_tin", lambda q: 0.9 * grain(q.p, 15, 21) + 4.0 * max(0.0, abs(q.p[2]) - 0.034) - 0.66)],
    "gr_fuse": [("gr_char", lambda q: (q.p[2] - 0.176) * 60 + 0.4 * grain(q.p, 60, 3))],
})


def grenade():
    def turn(prof, mk, sides=44, c=(0, 0, 0), mods=None, **kw):
        keep(turned(prof, c, mk, "z", sides=sides, mods=mods), p="Body", **kw)
    # the can: rolled rims, three ribs each side of the label
    body = [(-0.1300, 0.0), (-0.1300, 0.0915), (-0.1335, 0.0935), (-0.1345, 0.0965), (-0.1330, 0.0995), (-0.1290, 0.1008), (-0.1240, 0.1000), (-0.1215, 0.0970), (-0.1200, 0.0955)]
    for k in range(9):
        body.append((-0.112 + 0.0072 * k, 0.0955 - 0.0026 * (1 - math.cos(2 * math.pi * k / 2.67)) / 2))
    body += [(-0.0500, 0.0955)]
    body += [(-z, r) for (z, r) in reversed(body[1:])] + [(0.1300, 0.0)]
    turn(body, "gr_tin", fine=0.034)
    turn([(-0.0460, 0.0), (-0.0460, 0.0972), (-0.0454, 0.0978), (0.0454, 0.0978), (0.0460, 0.0972), (0.0460, 0.0)], "gr_label", sides=48, fine=0.0075, edge=0.2)
    # two turns of duct tape, neither straight, one end coming loose
    for (z, t, o) in ((-0.0760, 0.10, 1.0), (0.0740, -0.08, 4.0)):
        rg = []
        for (h, r) in ((-0.0150, 0.0945), (-0.0146, 0.0992), (-0.0138, 0.1000), (0.0138, 0.1000), (0.0146, 0.0992), (0.0150, 0.0945)):
            rg.append([(x * r / 0.1, y * r / 0.1, z + h + t * y + 0.0012 * noise.noise(Vector((x * 40, y * 40, o + (h > 0))))) for (x, y) in circle((0, 0), 0.1, 44)])
        keep(loft_rings("Tape", rg, "sg_tape", sharp=180), p="Body", fine=0.05, edge=0.3)
    # the lid's plate, bolts and the brass plug
    turn([(-0.1290, 0.0), (-0.1290, 0.0860), (-0.1330, 0.0850), (-0.1345, 0.0820), (-0.1345, 0.0)], "gr_lid", fine=0.034)
    for k in range(6):
        a = math.pi * k / 3 + 0.2
        c = (0.0640 * math.cos(a), 0.0640 * math.sin(a), 0)
        turn([(-0.1335, 0.0), (-0.1335, 0.0165), (-0.1360, 0.0160), (-0.1360, 0.0)], "sg_bare", sides=14, c=c, fine=0.02)
        turn([(-0.1350, 0.0), (-0.1350, 0.0118), (-0.1440, 0.0118), (-0.1455, 0.0100), (-0.1455, 0.0)], "sg_scuff", sides=6, c=c, fine=0.02)
    turn([(-0.1335, 0.0)] + lip(-0.1335, -0.1520, 0.0360, 0.0040) + [(-0.1520, 0.0)], "gl_steel", sides=26, fine=0.02)
    turn([(-0.1510, 0.0), (-0.1510, 0.0225), (-0.1690, 0.0225), (-0.1710, 0.0200), (-0.1710, 0.0)], "sg_brass", sides=6, fine=0.02)
    # the base: a pressed plate and the fuse in its nipple
    turn([(0.1290, 0.0), (0.1290, 0.0780), (0.1325, 0.0760), (0.1325, 0.0)], "gr_lid", fine=0.034)
    turn([(0.1315, 0.0)] + lip(0.1315, 0.1480, 0.0290, 0.0035) + [(0.1480, 0.0)], "gl_steel", sides=6, fine=0.02)
    turn([(0.1470, 0.0), (0.1470, 0.0140), (0.1590, 0.0130), (0.1600, 0.0115), (0.1600, 0.0)], "sg_brass", sides=18, fine=0.02)
    keep(rod([(0, 0, 0.155), (0.004, 0.012, 0.172), (0.016, 0.019, 0.188), (0.032, 0.016, 0.200)], (0.0078, 0.0078), "gr_fuse", sides=10), p="Body", fine=0.012)
    return {}
