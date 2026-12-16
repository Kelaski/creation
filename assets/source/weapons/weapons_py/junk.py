# What fills the launcher's two spare chambers (keter, 2026-12-16: "fill them with random items that
# would fit in there"): twelve finds off the street, each squeezed into a pipe 37 mm wide with its best
# side poking out at you. One .glb, one part per item, all at the same origin as a seated can, so the
# game shows any of them in any chamber (WeaponModel.JUNK).
# Modeled in millimeters about the chamber's axis: +y up, +z back out of the pipe at you, z 0 the drum's
# rear face. What lies in the pipe (z < 1) stays within PIPE of the axis; what pokes out within OUT, so
# it clears the cans beside it. tests/headless/launcher_junk_check holds the models to both.
PIPE, OUT_R = 18.5, 22.0
JUNK_Z = 0.0382                                         # the drum's rear face from a can's origin (m)

COLORS.update({
    "jk_tin": (0.56, 0.57, 0.58), "jk_tin_dk": (0.24, 0.245, 0.25), "jk_hole": (0.018, 0.016, 0.016), "jk_cola": (0.70, 0.055, 0.040), "jk_cola_dk": (0.36, 0.03, 0.025), "jk_white": (0.82, 0.79, 0.71), "jk_dirt": (0.20, 0.135, 0.075),
    "jk_rat": (0.235, 0.215, 0.205), "jk_rat_lt": (0.40, 0.365, 0.335), "jk_rat_dk": (0.115, 0.105, 0.10), "jk_pink": (0.76, 0.36, 0.35), "jk_pink_dk": (0.48, 0.18, 0.17), "jk_tooth": (0.86, 0.76, 0.46), "jk_eye": (0.012, 0.011, 0.012), "jk_glint": (0.95, 0.95, 0.93),
    "jk_water": (0.36, 0.60, 0.70), "jk_water_lt": (0.60, 0.79, 0.84), "jk_cap": (0.045, 0.16, 0.55), "jk_cap_lt": (0.13, 0.30, 0.72), "jk_label": (0.06, 0.22, 0.50),
    "jk_mar": (0.74, 0.085, 0.045), "jk_mar_y": (0.90, 0.60, 0.07), "jk_mar_g": (0.09, 0.40, 0.17), "jk_mar_dk": (0.36, 0.17, 0.07), "jk_wood": (0.43, 0.23, 0.095),
    "jk_cat": (0.76, 0.35, 0.095), "jk_cat_dk": (0.42, 0.155, 0.035), "jk_cat_lt": (0.88, 0.75, 0.56), "jk_iris": (0.50, 0.70, 0.10), "jk_iris_dk": (0.22, 0.40, 0.05),
    "jk_frog": (0.17, 0.43, 0.095), "jk_frog_dk": (0.075, 0.235, 0.05), "jk_frog_lt": (0.68, 0.72, 0.34), "jk_gold": (0.88, 0.60, 0.07),
    "jk_duck": (0.93, 0.66, 0.05), "jk_duck_dk": (0.62, 0.37, 0.035), "jk_bill": (0.86, 0.29, 0.035), "jk_bill_dk": (0.50, 0.12, 0.02),
    "jk_ball": (0.016, 0.016, 0.019), "jk_ball_lt": (0.075, 0.075, 0.085),
    "jk_corn": (0.90, 0.62, 0.07), "jk_corn_lt": (0.94, 0.77, 0.27), "jk_char": (0.065, 0.040, 0.025), "jk_husk": (0.36, 0.48, 0.13), "jk_husk_dk": (0.50, 0.40, 0.17), "jk_silk": (0.56, 0.33, 0.12),
    "jk_glass": (0.83, 0.79, 0.64), "jk_glass_dk": (0.28, 0.24, 0.19), "jk_brass": (0.66, 0.46, 0.15), "jk_brass_dk": (0.33, 0.20, 0.07), "jk_lead": (0.34, 0.345, 0.35),
    "jk_paper": (0.83, 0.80, 0.73), "jk_paper_dk": (0.60, 0.55, 0.46), "jk_tube": (0.47, 0.31, 0.175), "jk_tube_dk": (0.25, 0.155, 0.08),
    "jk_skin": (0.80, 0.47, 0.32), "jk_skin_dk": (0.66, 0.23, 0.16), "jk_hat": (0.64, 0.05, 0.035), "jk_hat_dk": (0.34, 0.025, 0.02), "jk_beard": (0.80, 0.78, 0.71), "jk_beard_dk": (0.52, 0.49, 0.43), "jk_clay": (0.60, 0.31, 0.19), "jk_coat": (0.06, 0.19, 0.42),
})
METAL |= {"jk_tin", "jk_tin_dk", "jk_brass", "jk_brass_dk", "jk_lead", "jk_ball", "jk_cap"}
PART_INFO["junk"] = {n: ((0.0, 0.0, 0.0), "a %s for one of the launcher's two spare chambers" % w, True) for n, w in (
    ("Soda", "soda can"), ("Rat", "rat"), ("Water", "water bottle"), ("Maraca", "maraca"), ("Cat", "cat"), ("Frog", "frog"),
    ("Duck", "rubber duck"), ("EightBall", "eight ball"), ("Corn", "corn cob"), ("Bulb", "light bulb"), ("Roll", "toilet roll"), ("Gnome", "garden gnome"))}


def _mm(q):
    return q.p[0] * 1000.0, q.p[1] * 1000.0, (q.p[2] - JUNK_Z) * 1000.0


def _spots(k, o, cut):
    """Grime or chips in patches: noise of scale 1/k m, showing where it tops `cut`."""
    return lambda q: grain(q.p, k, o) - cut


def _grime(o, more=0.0):
    """Dirt down in the corners and smeared on."""
    return lambda q: 0.55 * grain(q.p, 85, o) + 0.9 * min(q.nook, 0.8) - 0.72 + more


def _eight(q):
    """The eight ball's figure: two rings on its white disc (> 0 on the ink)."""
    x, y, z = _mm(q)
    if z < 0:
        return -1.0
    a, b = math.hypot(x, y - 2.75), math.hypot(x, y + 2.85)
    return max(0.85 - abs(a - 2.1), 0.95 - abs(b - 2.75))


def _cat_bars(q):
    x, y, z = _mm(q)
    top = max(0.9 + 0.10 * (y - 8) - abs(abs(x) - 4.2 - 0.05 * y) if y > 5.5 else -1.0, 1.1 + 0.08 * (y - 8) - abs(x) if y > 5.0 else -1.0)
    side = 1.1 - abs(y - 0.25 * abs(x) + 3.2) if abs(x) > 13.0 else -1.0
    side2 = 1.1 - abs(y - 0.25 * abs(x) - 1.6) if abs(x) > 13.8 else -1.0
    back = 2.2 - abs((z % 9.0) - 4.5) if z < -9 else -1.0
    return max(top, side, side2, back)


def _zig(q, z0, w, amp, n):
    x, y, z = _mm(q)
    t = (math.atan2(y, x) / (2 * math.pi) * n) % 1.0
    return w - abs(z - z0 - amp * (4 * abs(t - 0.5) - 1))


def _rows(q):
    """The corn's gaps burn first: charred on one side."""
    x, y, z = _mm(q)
    return 0.6 * grain(q.p, 60, 3) + 0.06 * (x - 0.6 * y) - 0.62


WEAR.update({
    "jk_tin": [("jk_tin_dk", _grime(3.0, 0.1)), ("jk_dirt", _spots(95, 9.0, 0.56))],
    "jk_cola": [("jk_white", lambda q: 1.5 - abs(_mm(q)[2] + 13 - 3.4 * math.sin(math.atan2(q.p[1], q.p[0]) * 2 + 0.6))), ("jk_tin", lambda q: grain(q.p, 120, 5.0) + 0.6 * q.edge - 0.68), ("jk_cola_dk", _spots(60, 2.0, 0.5))],
    "jk_rat": [("jk_rat_lt", lambda q: 0.5 * grain(q.p, 150, 4.0, 60) - 0.1 * (_mm(q)[1] + 5.5)), ("jk_rat_dk", lambda q: grain(q.p, 170, 8.0, 55) - 0.42)],
    "jk_pink": [("jk_pink_dk", lambda q: 0.5 * grain(q.p, 130, 2.0) + 0.9 * min(q.nook, 0.7) - 0.60)],
    "jk_water": [("jk_water_lt", lambda q: 1.6 - abs(math.atan2(q.p[1], q.p[0]) - 2.15) * 7.0 - 0.4 * grain(q.p, 60, 3.0)), ("jk_dirt", _spots(90, 12.0, 0.54))],
    "jk_label": [("jk_white", lambda q: 1.4 - abs(_mm(q)[2] + 34)), ("jk_water_lt", lambda q: 1.0 - abs(_mm(q)[2] + 41 - 1.5 * math.sin(math.atan2(q.p[1], q.p[0]) * 6)))],
    "jk_cap": [("jk_cap_lt", lambda q: q.edge * 1.2 + 0.4 * grain(q.p, 120, 3.0) - 0.62), ("jk_dirt", _spots(95, 6.0, 0.66))],
    "jk_mar": [("jk_mar_y", lambda q: _zig(q, -3.4, 1.15, 1.5, 11)), ("jk_mar_g", lambda q: 1.5 - abs(_mm(q)[2] + 8.2)), ("jk_mar_y", lambda q: 1.9 - abs(_mm(q)[2] + 13.4)), ("jk_mar_g", lambda q: 1.2 - abs(math.hypot(q.p[0], q.p[1]) * 1000 - 6.6) if _mm(q)[2] > 0 else -1.0), ("jk_mar_dk", lambda q: grain(q.p, 105, 7.0) - 0.60)],
    "jk_wood": [("jk_mar_dk", lambda q: 0.8 * grain(q.p, 160, 5.0, 30) - 0.36)],
    "jk_cat": [("jk_cat_dk", _cat_bars), ("jk_cat_lt", lambda q: 0.5 * grain(q.p, 150, 4.0, 60) - 0.12 * (_mm(q)[1] + 9.5))],
    "jk_cat_lt": [("jk_paper_dk", _grime(5.0))],
    "jk_iris": [("jk_iris_dk", lambda q: 1.6 * grain(q.p, 420, 3.0) - 0.55)],
    "jk_frog": [("jk_frog_lt", lambda q: -0.28 * (_mm(q)[1] + 5.2 - 0.016 * _mm(q)[0] ** 2) + 0.25 * grain(q.p, 110, 3.0)), ("jk_frog_dk", lambda q: grain(q.p, 125, 15.0) - 0.36)],
    "jk_duck": [("jk_duck_dk", _grime(7.0)), ("jk_dirt", lambda q: grain(q.p, 90, 21.0) - 0.56)],
    "jk_bill": [("jk_bill_dk", _grime(2.0))],
    "jk_ball": [("jk_white", lambda q: 8.3 - math.hypot(_mm(q)[0], _mm(q)[1]) if _mm(q)[2] > 0 else -1.0), ("jk_ball", _eight), ("jk_ball_lt", lambda q: 0.9 * grain(q.p, 260, 5.0, 40) - 0.62)],
    "jk_white": [("jk_paper_dk", _spots(90, 4.0, 0.62))],
    "jk_corn": [("jk_char", _rows), ("jk_corn_lt", lambda q: q.edge * 0.5 + 0.8 * grain(q.p, 110, 9.0) - 0.48)],
    "jk_husk": [("jk_husk_dk", lambda q: 0.8 * grain(q.p, 120, 3.0, 25) + 0.7 * q.edge - 0.48)],
    "jk_glass": [("jk_glass_dk", lambda q: 1.3 * grain(q.p, 110, 2.0) + 0.06 * (_mm(q)[2] + 3.0) - 0.60)],
    "jk_brass": [("jk_brass_dk", _grime(8.0, 0.12)), ("jk_lead", lambda q: grain(q.p, 130, 3.0) - 0.66)],
    "jk_paper": [("jk_dirt", _spots(75, 17.0, 0.56)), ("jk_paper_dk", lambda q: grain(q.p, 60, 9.0) - 0.42)],
    "jk_tube": [("jk_tube_dk", lambda q: 0.5 - abs((math.atan2(q.p[1], q.p[0]) / 6.2832 + _mm(q)[2] / 26.0) % 1.0 - 0.5) * 8.0)],
    "jk_skin": [("jk_skin_dk", lambda q: 1.0 - abs(math.hypot(abs(_mm(q)[0]) - 8.5, _mm(q)[1] + 4.0)) / 3.6), ("jk_clay", lambda q: grain(q.p, 120, 5.0) + 0.5 * q.edge - 0.66)],
    "jk_hat": [("jk_hat_dk", _grime(4.0)), ("jk_clay", lambda q: grain(q.p, 95, 11.0) + 0.7 * q.edge - 0.64)],
    "jk_beard": [("jk_beard_dk", lambda q: 0.9 * grain(q.p, 190, 3.0) + 0.5 * min(q.nook, 0.7) - 0.42)],
})


# ---- pieces, in mm ---------------------------------------------------------------------------------
def _set(ob, at=(0, 0, 0), rot=(0, 0, 0), sc=(1, 1, 1), warp=None, fine=2.6, bevel=0.0, seg=2, edge=1.0, own=False, deg=40.0):
    """Places a piece made about the origin (mm): scaled, bent by warp(p), turned (degrees about x, y, z)
    and moved, then filed in meters."""
    m = Matrix.Rotation(math.radians(rot[2]), 3, "Z") @ Matrix.Rotation(math.radians(rot[1]), 3, "Y") @ Matrix.Rotation(math.radians(rot[0]), 3, "X")
    for v in ob.data.vertices:
        p = Vector(b2g(v.co))
        p = Vector((p.x * sc[0], p.y * sc[1], p.z * sc[2]))
        p = m @ p + Vector(at)
        if warp:
            p = Vector(warp(p))
        v.co = g2b((p.x * 0.001, p.y * 0.001, p.z * 0.001 + JUNK_Z))
    ob.data.update()
    return keep(ob, bevel=bevel * 0.001, seg=seg, fine=fine * 0.001, edge=edge, own=own, deg=deg)


def _ball(at, r, mk, rot=(0, 0, 0), n=32, **kw):
    r = r if isinstance(r, (tuple, list)) else (r, r, r)
    m = few(max(6, n // 2), 5)
    prof = [(-math.cos(math.pi * k / m), math.sin(math.pi * k / m)) for k in range(m + 1)]
    prof[0], prof[-1] = (-1.0, 0.0), (1.0, 0.0)
    return _set(turned(prof, (0, 0, 0), mk, sides=n), at, rot, r, **kw)


def _lathe(prof, mk, at=(0, 0, 0), rot=(0, 0, 0), n=44, **kw):
    return _set(turned(prof, (0, 0, 0), mk, sides=n), at, rot, **kw)


def _open(prof, mk, at=(0, 0, 0), rot=(0, 0, 0), n=44, **kw):
    return _set(ring(prof, (0, 0, 0), mk, sides=n), at, rot, **kw)


def _rope(path, size, mk, n=10, **kw):
    size = [(s, s) if not isinstance(s, (tuple, list)) else s for s in size] if isinstance(size, list) else (size, size)
    return _set(rod(path, size, mk, sides=n), **kw)


# ---- the finds --------------------------------------------------------------------------------------
def _soda():
    section("Soda")
    def dent(p):                                        # squeezed a little out of true, one rim bent in
        k = math.exp(-((p.x + 14) ** 2 + (p.y - 9) ** 2) / 40.0)
        return (p.x + 1.1 * k, p.y - 0.9 * k, p.z - 1.3 * k)
    _lathe([(-58, 0), (-58, 11.5), (-59.5, 13), (-59.5, 14.2), (-57.5, 15.2), (-52, 17.9), (-50, 18.1), (3, 18.1), (4.6, 17.8), (7.7, 16.2), (7.2, 15.5), (6.3, 12.5), (6.3, 0)], "jk_cola", warp=dent, fine=2.2, edge=0.4)
    _open([(7.6, 15.9), (8.2, 16.5), (9.0, 16.6), (9.5, 16.1), (9.5, 15.3), (9.0, 14.8), (6.4, 14.3), (6.4, 13.0), (7.0, 13.0), (7.6, 15.9)], "jk_tin", warp=dent, fine=2.5)
    _lathe([(6.0, 0), (6.0, 14.0), (6.9, 14.2), (6.9, 13.2), (7.3, 12.6), (7.3, 0)], "jk_tin", warp=dent, fine=2.5)
    _set(end_plate([(5.0 * math.cos(a), 6.0 * math.sin(a)) for a in [2 * math.pi * k / 32 for k in range(32)]], 7.2, 7.5, "jk_hole"), at=(0, -6.2, 0), fine=6)
    tab = [(3.9 * math.cos(a) * (1 + 0.1 * math.sin(a)), 7.2 * math.sin(a)) for a in [2 * math.pi * k / 36 for k in range(36)]]
    _set(end_plate(tab, 0, 1.1, "jk_tin", holes=[circle((0, 3.6), 2.1, 20)]), at=(0, 2.2, 7.9), rot=(-5, 0, 7), bevel=0.35, fine=2.5)
    _lathe([(7.2, 0), (7.2, 1.9), (9.2, 1.7), (9.6, 1.1), (9.6, 0)], "jk_tin_dk", at=(0, 0.0, 0), n=18, fine=4)


def _rat():
    section("Rat")
    G = "jk_rat"
    z = -3.0
    _lathe([(-58, 0), (-57, 8), (-50, 14.5), (-38, 17.6), (-20, 17.8), (-8, 17.2), (0, 14.6), (5, 12.0), (10, 9.0), (14.5, 6.0), (18, 3.6), (20, 1.6), (20.4, 0)], G, at=(0, -1.0, z), fine=1.9,
           warp=lambda p: (p.x * (1 + 0.05 * math.sin(p.z * 0.3)), p.y - max(0.0, p.z - 2) * 0.09 + (1.6 if p.y > 4 and 4 < p.z < 10 else 0) * math.exp(-p.x ** 2 / 60), p.z))
    _ball((0, -2.9, z + 20.2), (2.9, 2.4, 2.3), "jk_pink", n=20, fine=1.4)
    for s in (-1, 1):
        nick = lambda p, s=s: (p.x, p.y - (2.6 * math.exp(-((p.x - 14.5) ** 2 + (p.y - 15) ** 2) / 4.0) if s > 0 else 0.0), p.z)      # one ear is torn
        _ball((s * 10.2, 9.4, z + 7.0), (6.9, 7.2, 1.7), G, rot=(-12, s * 14, 0), n=30, warp=nick, fine=1.6)
        _ball((s * 10.0, 9.2, z + 8.2), (5.0, 5.4, 1.3), "jk_pink", rot=(-12, s * 14, 0), n=26, warp=nick, fine=1.6)
        _ball((s * 6.3, 3.4, z + 11.6), (2.5, 2.7, 2.3), "jk_eye", n=20, fine=3)
        _ball((s * 6.3 - 0.8, 4.5, z + 13.4), 0.75, "jk_glint", n=10, fine=3, own=True)
        _rope([(s * 3.9, 6.3, z + 12.8), (s * 6.6, 7.0, z + 12.2), (s * 8.9, 5.4, z + 10.6)], 0.75, "jk_rat_dk", fine=3)      # a heavy brow
        for k, (dy, dz) in enumerate(((2.2, 1.0), (0.2, 2.2), (-2.0, 1.6))):
            _rope([(s * 2.6, -4.4 + 0.6 * dy, z + 18.4), (s * 9, -4.6 + 1.6 * dy, z + 18.6), (s * 15.5, -5.6 + 2.4 * dy, z + 15.6 + dz)], [0.34, 0.28, 0.14], "jk_beard_dk", n=6, fine=6, own=True)
        # paws hooked over the pipe's edge
        _ball((s * 8.4, -13.4, z + 5.6), (3.4, 2.5, 3.4), "jk_pink", n=20, fine=1.8)
        for k in (-1, 0, 1):
            _rope([(s * 8.4 + k * 2.0, -13.4, z + 7.2), (s * 8.4 + k * 2.4, -14.6, z + 9.0), (s * 8.4 + k * 2.6, -16.6, z + 8.6)], [0.95, 0.95, 0.6], "jk_pink", n=8, fine=3)
        _set(end_plate(fillet([(-1.15, 0), (1.15, 0), (1.0, -4.0), (-1.0, -4.0)], 0.4, 3), 0, 1.1, "jk_tooth"), at=(s * 1.2, -5.6, z + 17.4), rot=(8, 0, 0), bevel=0.3, fine=3)
    _ball((0, -6.2, z + 15.6), (4.4, 2.2, 3.6), "jk_rat_lt", n=20, fine=2)


def _water():
    section("Water")
    ribs = []
    for k in range(17):
        ribs.append((-25 + k * 1.25, 17.6 - 0.8 * (1 - math.cos(2 * math.pi * k / 5.33)) / 2))
    _lathe([(-58, 0), (-58, 14), (-56, 17), (-53, 17.7), (-50, 17.7), (-49.6, 17.1), (-26.5, 17.1), (-26, 17.6)] + ribs + [(-4, 17.5), (-1, 16.4), (1.5, 14.2), (3.5, 11.4), (5.0, 9.0), (5.8, 7.8), (5.8, 0)], "jk_water", fine=2.2,
           warp=lambda p: (p.x + 1.2 * math.exp(-((p.x + 13) ** 2 + (p.y + 9) ** 2) / 30) * (1 if p.z > -6 else 0.4), p.y, p.z))
    _lathe([(-49, 0), (-49, 17.5), (-27, 17.5), (-27, 0)], "jk_label", fine=2.0, edge=0.2)
    _open([(5.2, 7.4), (5.2, 9.4), (5.7, 9.9), (6.5, 9.9), (7.0, 9.4), (7.0, 7.4), (5.2, 7.4)], "jk_water_lt", fine=3)
    n = few(96, 24)
    _lathe([(7.2, 0), (7.2, 8.6), (8.6, 8.6), (8.8, 8.3), (9.1, 8.5), (15.0, 8.4), (15.9, 7.9), (16.2, 7.2), (16.2, 0)], "jk_cap", at=(0, 0, 0), n=40, fine=2.2)
    for k in range(few(26, 12)):
        a = 2 * math.pi * k / few(26, 12)
        _rope([(8.4 * math.cos(a), 8.4 * math.sin(a), 9.4), (8.35 * math.cos(a), 8.35 * math.sin(a), 14.9)], 0.50, "jk_cap", n=6, fine=6, edge=0.4)
    _open([(16.0, 4.6), (16.0, 5.2), (16.5, 5.1), (16.5, 4.7), (16.0, 4.6)], "jk_cap_lt", n=30, fine=3, own=True)


def _maraca():
    section("Maraca")
    _lathe([(-21, 0), (-20.5, 5), (-18, 10.5), (-14, 14.9), (-9, 17.6), (-4, 18.1), (1, 17.2), (5, 14.8), (8, 11.2), (10.0, 6.6), (10.8, 2.4), (10.9, 0)], "jk_mar", n=56, fine=1.25, edge=0.4)
    _lathe([(10.2, 0), (10.2, 3.3), (11.2, 3.5), (12.2, 2.8), (13.0, 1.6), (13.2, 0)], "jk_wood", n=22, fine=2.2)
    for k in range(9):                                  # painted dots stand a little proud
        a = 2 * math.pi * k / 9
        _ball((10.9 * math.cos(a), 10.9 * math.sin(a), 7.75), (1.5, 1.5, 0.75), "jk_white", rot=(-48 * math.sin(a), 48 * math.cos(a), 0), n=14, fine=3)
    _rope([(0, 0, -20), (0, 0, -40), (0.6, 0, -62)], [4.4, 3.6, 4.6], "jk_wood", n=18, fine=2.4)
    _open([(-24, 4.0), (-24, 5.6), (-23, 6.2), (-20.4, 6.2), (-19.4, 5.6), (-19.4, 4.0), (-24, 4.0)], "jk_silk", n=24, fine=3)


def _cat():
    section("Cat")
    O = "jk_cat"
    z = -4.0
    _lathe([(-56, 0), (-54, 9), (-46, 15), (-34, 17.2), (-16, 17.4), (-8, 17.6), (-1, 17.6), (5, 16.0), (10, 12.2), (13.2, 6.8), (14.2, 2.4), (14.3, 0)], O, at=(0, -0.6, z), n=52, fine=1.5,
           warp=lambda p: (p.x, p.y * (0.96 if p.y > 0 else 0.98), p.z))
    for s in (-1, 1):
        bend = lambda p, s=s: (p.x, p.y - (2.2 * math.exp(-((p.x + 14.6) ** 2 + (p.y - 13.5) ** 2) / 3.0) if s < 0 else 0.0), p.z)      # a notch out of one ear
        _lathe([(-3, 5.4), (0, 5.2), (4, 3.5), (7.5, 1.6), (9.0, 0.6), (9.3, 0)], O, at=(s * 9.6, 9.6, z + 7.0), rot=(-76, 0, -s * 20), n=26, fine=1.6, warp=bend)
        _lathe([(-1, 3.7), (3, 2.6), (6.0, 1.1), (7.0, 0)], "jk_pink", at=(s * 9.4, 9.3, z + 9.3), rot=(-76, 0, -s * 20), n=20, fine=1.8, warp=bend)
        _ball((s * 6.9, 1.8, z + 10.6), (4.3, 4.0, 3.4), "jk_iris", n=28, fine=1.3)
        _ball((s * 6.7, 1.7, z + 12.9), (1.0, 3.0, 1.5), "jk_eye", n=16, fine=3)
        _ball((s * 6.7 - 1.3, 3.2, z + 13.6), 0.65, "jk_glint", n=10, fine=3, own=True)
        # lids: half shut, it has seen enough
        _rope([(s * 2.4, 2.9, z + 13.3), (s * 5.2, 4.7, z + 13.7), (s * 8.6, 5.3, z + 12.2), (s * 11.2, 4.2, z + 9.0)], [1.0, 1.45, 1.45, 0.9], O, n=12, fine=1.8)
        _ball((s * 3.1, -6.2, z + 13.1), (4.1, 3.3, 3.2), "jk_cat_lt", n=24, fine=1.8)
        for k in (0, 1, 2):
            _rope([(s * 4.4, -5.6 - 0.9 * k, z + 15.2), (s * 11, -4.8 - 1.9 * k, z + 15.6), (s * 16.2, -5.4 - 2.8 * k, z + 11.8)], [0.32, 0.28, 0.13], "jk_glint", n=6, fine=6, own=True)
            _ball((s * (2.8 + 1.3 * k), -5.9 - 0.5 * (k % 2), z + 16.2 - 0.35 * k), 0.36, "jk_cat_dk", n=8, fine=4, own=True)
    _ball((0, -9.2, z + 11.8), (3.4, 2.0, 2.8), "jk_cat_lt", n=18, fine=2)
    _lathe([(-1.4, 0), (-1.2, 1.4), (0, 2.1), (1.1, 1.5), (1.5, 0)], "jk_pink", at=(0, -3.4, z + 15.2), n=18, fine=1.6, warp=lambda p: (p.x * (1.0 + 0.32 * (p.y + 3.4) / 2.0), p.y, p.z))
    # a plaster over an old scrape
    _set(end_plate(fillet([(-4.2, -1.5), (4.2, -1.5), (4.2, 1.5), (-4.2, 1.5)], 1.4, 5), 0, 0.8, "jk_skin"), at=(-5.6, 9.6, z + 10.3), rot=(-38, -22, 24), bevel=0.25, fine=1.6, own=True)


def _frog():
    section("Frog")
    F = "jk_frog"
    z = -3.0
    _lathe([(-54, 0), (-52, 9), (-44, 14.6), (-30, 16.8), (-12, 17.4), (-3, 17.8), (3, 17.0), (8, 14.0), (11.6, 9.0), (13.4, 4.0), (13.8, 0)], F, at=(0, -1.6, z), n=54, fine=1.35,
           warp=lambda p: (p.x, -1.6 + (p.y + 1.6) * (0.90 if p.y > -1.6 else 0.94), p.z))
    for s in (-1, 1):
        _ball((s * 9.0, 9.2, z + 7.6), (6.2, 6.2, 6.0), F, n=30, fine=1.7)
        _ball((s * 9.2, 9.6, z + 10.4), (4.7, 4.5, 4.3), "jk_gold", n=26, fine=2)
        _ball((s * 9.0, 9.5, z + 13.4), (2.7, 1.55, 1.6), "jk_eye", n=18, fine=3)
        _ball((s * 9.0 - 1.4, 10.9, z + 14.2), 0.7, "jk_glint", n=10, fine=3, own=True)
        _rope([(s * 4.6, 11.2, z + 11.8), (s * 8.2, 13.7, z + 11.9), (s * 12.0, 13.0, z + 10.4), (s * 14.0, 10.6, z + 8.6)], [0.8, 1.25, 1.25, 0.8], F, n=12, fine=2)
        _ball((s * 2.3, 1.6, z + 13.4), (0.75, 0.55, 0.5), "jk_eye", n=10, fine=3)
        for (x, y, dz, r) in ((13.2, -1.0, 6.9, 1.2), (11.4, 2.2, 8.4, 0.9), (14.4, 2.6, 4.9, 0.9), (6.8, 3.4, 11.4, 0.7)):      # warts
            _ball((s * x, y, z + dz), (r, r, r * 0.8), F, n=12, fine=2.4, own=True)
        # fingers with round pads over the edge
        for k in (-1, 0, 1):
            x = s * (8.8 + k * 3.0)
            _rope([(x, -12.6 + abs(k) * 0.4, z + 3.0), (x * 1.01, -14.4, z + 7.2), (x * 1.02, -15.6, z + 7.8)], [1.15, 1.0, 1.0], F, n=10, fine=2.2)
            _ball((x * 1.02, -15.7, z + 8.0), (1.65, 1.5, 1.2), "jk_frog_lt", n=14, fine=2.4)
    _rope([(-14.6, -2.2, z + 7.3), (-9.5, -5.0, z + 11.3), (0, -6.0, z + 13.6), (9.5, -5.0, z + 11.3), (14.6, -2.2, z + 7.3)], [0.45, 0.75, 0.75, 0.75, 0.45], "jk_frog_dk", n=10, fine=2.4)


def _duck():
    section("Duck")
    Y = "jk_duck"
    z = -4.0
    _lathe([(-52, 0), (-51, 8), (-44, 14.5), (-32, 17.2), (-20, 16.4), (-14, 15.8), (-8, 16.9), (-2, 17.8), (4, 17.0), (9, 14.2), (12.8, 9.6), (14.8, 4.4), (15.2, 0)], Y, n=54, at=(0, 0, z), fine=1.7, edge=0.4)
    # the bill: two lips, a little open
    up = [(7.6 * math.cos(a), 3.6 * math.sin(a) * (1.0 if math.sin(a) > 0 else 0.28)) for a in [2 * math.pi * k / 30 for k in range(30)]]
    for (k, y, l, t, mk) in ((1.0, -2.7, 10.4, 4.0, "jk_bill"), (0.80, -4.1, 7.8, -10.0, "jk_bill")):
        rs = []
        for (w, d) in ((0.86, -5.0), (0.90, 0.0), (1.0, 3.0), (1.02, 5.5), (0.92, 7.6), (0.66, 9.0), (0.34, 9.7)):
            rs.append([(x * w * k, (yy if t > 0 else -yy * 0.8) * (0.45 + 0.55 * w), d * l / 9.7) for (x, yy) in up])
        _set(loft_rings("Bill", rs, mk, sharp=180), at=(0, y, z + 12.0), rot=(-t, 0, 0), fine=1.7)
    for s in (-1, 1):
        _ball((s * 1.7, 0.5, z + 16.6), (0.6, 0.5, 0.8), "jk_bill_dk", n=10, fine=3, own=True)
        _ball((s * 7.0, 4.6, z + 11.2), (3.3, 3.8, 2.5), "jk_white", n=26, fine=2)
        _ball((s * 6.6, 4.5, z + 12.9), (1.9, 2.3, 1.5), "jk_eye", n=20, fine=3)
        _ball((s * 6.6 - 0.8, 5.5, z + 14.2), 0.65, "jk_glint", n=10, fine=3, own=True)
        _rope([(s * 3.6, 7.6, z + 12.9), (s * 7.0, 9.7, z + 11.4), (s * 10.2, 8.4, z + 9.6)], [0.5, 0.85, 0.5], Y, n=10, fine=2.4)
    _rope([(0, 13.2, z + 6.6), (0.3, 17.2, z + 7.6), (1.8, 18.6, z + 10.4), (3.4, 17.4, z + 12.4)], [1.7, 1.5, 1.2, 0.6], Y, n=12, fine=2.2)
    _rope([(-1.2, 13.0, z + 7.2), (-2.6, 16.6, z + 8.8), (-4.6, 17.2, z + 10.8)], [1.3, 1.1, 0.5], Y, n=10, fine=2.4)


def _eightball():
    section("EightBall")
    if not LITE:
        _ball((0, 0, -8.2), 18.3, "jk_ball", n=72, fine=0.95, edge=0.1)
        return
    # too few corners to paint the number on: cut out instead
    _ball((0, 0, -8.2), 18.3, "jk_eye", n=72, edge=0.1)
    _lathe([(5.0, 0), (5.0, 8.3), (8.25, 8.3), (9.6, 5.0), (10.25, 0)], "jk_white", n=44)
    for (y, r) in ((2.75, 2.1), (-2.85, 2.75)):
        _open([(7.0, r - 0.8), (10.6 - 0.02 * r * r, r - 0.8), (10.5 - 0.02 * r * r, r + 0.8), (7.0, r + 0.8), (7.0, r - 0.8)], "jk_hole", at=(0, y, 0), n=36)


def _corn():
    section("Corn")
    z = -14.0
    R = lambda h: 14.2 * math.sqrt(max(0.0, 1.0 - (max(0.0, h - 2.0) / 29.0) ** 2.3))
    _lathe([(-42, 0), (-42, 9), (-38, 13.0)] + [(h, R(h) - 0.5) for h in (-30, -10, 2, 8, 14, 19, 23, 26, 28.6, 30.4)] + [(31, 0)], "jk_silk", at=(0, 0, z), n=36, fine=3.5)
    rows, turns, step, size = (11, 10, 4.0, 1.45) if LITE else (16, 14, 2.72, 1.0)
    for r in range(rows):
        h = -9.5 + r * step
        rr = R(h)
        m = turns if rr > 11.0 else max(5, round(2 * math.pi * rr / (5.6 * size)))
        if rr < 3.2:
            continue
        for k in range(m):
            a = 2 * math.pi * (k + 0.5 * (r % 2) + 0.06 * math.sin(r * 5.1 + k * 2.3)) / m
            slope = math.degrees(math.atan2(R(h - 1) - R(h + 1), 2.0))
            w = math.pi * rr / m * 0.98
            if r == (5 if LITE else 8) and k in (3, 4):                  # a bite is missing
                continue
            _ball((rr * math.cos(a), rr * math.sin(a), z + h), (1.75, w, 1.42 * size), "jk_corn", rot=(0, -slope, math.degrees(a)), n=12, fine=2.2, edge=0.5)
    _ball((0, 0, z + 30.6), (2.0, 2.0, 1.5), "jk_corn", n=12, fine=2)
    # husk leaves, dried and curling away
    for (a, l, c, w) in ((25, 20, 3.3, 8.0), (100, 24, 4.3, 8.6), (172, 18, 2.6, 7.6), (238, 23, 4.1, 8.4), (310, 21, 3.3, 8.2)):
        rs = []
        for k in range(few(10, 5) + 1):
            t = k / few(10, 5)
            zz = -44 + t * (44 + z + l + 2.0)
            half = w * (1 - 0.15 * (1 - t)) * math.sqrt(max(0.004, 1 - max(0.0, (t - 0.45) / 0.552) ** 2.2))
            rad = 15.7 + 0.5 * (a % 3) / 2 + 0.8 * t + c * max(0.0, (t - 0.72) / 0.28) ** 1.7
            arc = [(rad, half, -1), (rad, half, 1)]
            ring_ = []
            for (d, sg) in ((0.45, 1), (-0.45, -1)):
                for i in range(few(8, 4) + 1):
                    u = (-1 + 2 * i / few(8, 4)) * sg
                    ang = math.radians(a) + u * half / 16.2
                    q = rad + d + 0.35 * math.cos(u * 9.0)
                    ring_.append((q * math.cos(ang), q * math.sin(ang), zz))
            rs.append(ring_)
        _set(loft_rings("Husk", rs, "jk_husk", sharp=60), fine=2.6, edge=0.5)


def _bulb():
    section("Bulb")
    # screwed-off end out: the glass shoulder fills the pipe, the brass thread points at you
    _lathe([(-58, 0), (-57.6, 5), (-55, 10.5), (-50, 15.2), (-44, 17.6), (-38, 18.2), (-31, 17.9), (-22, 16.6), (-12, 14.6), (-5, 12.6), (0, 10.6), (1.5, 9.9)], "jk_glass", n=48, fine=2.0, edge=0.2)
    _lathe([(0.6, 0), (0.6, 10.3), (1.1, 10.8), (2.0, 10.8), (2.5, 10.2), (2.5, 0)], "jk_brass", n=40, fine=2.2)
    # one thread, wound up in a spiral
    pts = [(9.3 * math.cos(t), 9.3 * math.sin(t), 2.6 + 10.2 * t / (2 * math.pi * 4)) for t in [2 * math.pi * 4 * k / 88 for k in range(89)]]
    _lathe([(2, 0), (2, 9.2), (13.2, 9.0), (14.2, 8.3), (14.2, 0)], "jk_brass", n=40, fine=2.2)
    hel = []
    for k, q in enumerate(pts):
        u, r = Vector((q[0], q[1], 0)).normalized(), 1.0 * min(1.0, 0.25 + k / 8.0, 0.25 + (88 - k) / 8.0)
        hel.append([tuple(Vector(q) + u * (r * 0.95 * math.cos(b)) + Vector((0, 0, r * math.sin(b)))) for b in [2 * math.pi * j / few(10, 5) for j in range(few(10, 5))]])
    _set(loft_rings("Thread", hel, "jk_brass", sharp=180), fine=2.4)
    _lathe([(13.8, 0), (13.8, 8.0), (15.4, 6.4), (16.6, 4.6), (16.6, 0)], "jk_hole", n=32, fine=3)
    _lathe([(16.2, 0), (16.2, 3.4), (17.2, 3.1), (18.0, 2.0), (18.2, 0)], "jk_lead", n=22, fine=2.2)
    _ball((8.4, 2.4, 14.0), (1.5, 1.2, 0.9), "jk_lead", n=12, fine=2, own=True)


def _roll():
    section("Roll")
    squash = lambda p: (p.x * 1.0, p.y * 0.965, p.z)
    # a wound spiral, its turns not quite level
    prof = [(-52, 6.6), (-52, 17.6), (-51, 18.2), (5.2, 18.2), (6.4, 17.7)]
    for k in range(12):
        r = 17.2 - k * 0.83
        h = 6.5 + 0.45 * math.sin(k * 1.9) + 0.035 * k
        prof += [(h, r + 0.30), (h + 0.05, r), (h - 0.55, r - 0.36)]
    prof += [(6.0, 7.2), (5.5, 6.6), (-52, 6.6)]
    _open(prof, "jk_paper", n=56, warp=squash, fine=1.9, edge=0.3)
    _open([(-52, 5.6), (-52, 6.7), (7.4, 6.7), (7.8, 6.3), (7.6, 5.7), (-52, 5.6)], "jk_tube", n=40, warp=squash, fine=1.9)
    # the loose end, torn, hanging back over the edge
    rs = []
    for k in range(13):
        t = k / 12
        a = math.radians(62 - 74 * min(1.0, t * 1.55))
        rad = 18.45 + 1.05 * t
        drop = max(0.0, t - 0.62) * 15.0
        x, y = rad * math.cos(a), rad * math.sin(a) * 0.97 - drop
        n = Vector((math.cos(a), math.sin(a), 0)) if t < 0.62 else Vector((1, 0.15, 0)).normalized()
        row = []
        for (d, sg) in ((0.3, 1), (-0.3, -1)):
            for i in range(9):
                u = (-1 + 2 * i / 8) * sg
                tear = (0.9 * math.sin(i * 2.7) if sg > 0 else 0.9 * math.sin((8 - i) * 2.7)) if k == 12 else 0.0
                row.append((x + n.x * d + 0.35 * math.sin(u * 4 + t * 5), y + n.y * d + tear, 7.3 + 3.2 * u))
        rs.append(row)
    _set(loft_rings("Loose", rs, "jk_paper", sharp=60), warp=lambda p: p, fine=2.2, edge=0.3)


def _gnome():
    section("Gnome")
    z = -6.0
    _lathe([(-54, 0), (-54, 15.5), (-52, 17.0), (-30, 17.4), (-12, 16.6), (-6, 15.4), (-6, 0)], "jk_coat", at=(0, 0, 0), n=44, fine=3)
    _ball((0, -2.0, z + 0.5), (16.2, 14.6, 14.6), "jk_skin", n=44, fine=1.6)
    for s in (-1, 1):
        _ball((s * 5.8, 0.8, z + 13.4), (2.0, 2.5, 1.5), "jk_white", n=18, fine=2.4)
        _ball((s * 5.5, 0.7, z + 14.5), (1.15, 1.6, 0.8), "jk_eye", n=14, fine=3)
        _ball((s * 5.5 - 0.5, 1.5, z + 15.2), 0.42, "jk_glint", n=8, fine=3, own=True)
        _rope([(s * 2.8, 3.4, z + 14.4), (s * 6.0, 4.7, z + 13.9), (s * 9.4, 3.2, z + 11.8)], [0.9, 1.35, 0.6], "jk_beard", n=12, fine=1.8)
        _rope([(s * 0.8, -6.0, z + 16.6), (s * 5.0, -6.8, z + 16.6), (s * 9.4, -7.6, z + 14.2), (s * 12.8, -5.4, z + 11.4)], [2.0, 2.5, 1.8, 0.6], "jk_beard", n=16, fine=1.6)
        _ball((s * 14.6, -2.0, z + 5.0 + 3.0), (2.6, 3.4, 2.0), "jk_skin", n=18, fine=2)
    _ball((0, -2.6, z + 17.2), (4.1, 3.9, 3.8), "jk_skin_dk", n=26, fine=2)
    # the beard: locks combed down and out
    for k in range(7):
        a = math.radians(-90 + (k - 3) * 23)
        x, y = math.cos(a), math.sin(a)
        _rope([(x * 6.0, y * 6.0 - 1.0, z + 12.2), (x * 10.6, y * 10.4 - 0.6, z + 13.0 - abs(k - 3) * 0.7), (x * 15.4, y * 14.8 - 0.4, z + 10.4 - abs(k - 3) * 0.6)], [(3.6, 2.8), (3.9, 2.9), (1.2, 1.0)], "jk_beard", n=14, fine=1.7)
    # his hat, flopped over at the tip
    _open([(-1.4, 13.6), (-1.6, 17.0), (0.0, 17.9), (1.8, 17.2), (2.0, 13.6), (-1.4, 13.6)], "jk_hat", at=(0, 10.6, z - 4.0), rot=(-74, 0, 0), n=44, fine=1.8,
          warp=lambda p: (p.x * 0.77, p.y - 0.4, p.z))
    _rope([(0, 8.6, z - 4.0), (0, 10.4, z + 4.0), (0.8, 11.8, z + 10.5), (3.6, 13.0, z + 16.0), (7.4, 12.2, z + 19.4), (10.0, 8.8, z + 20.0)], [(13.6, 7.4), (13.0, 6.8), (9.6, 5.6), (5.4, 4.0), (2.8, 2.5), (1.4, 1.3)], "jk_hat", n=36, fine=1.7)
    _ball((10.2, 7.6, z + 20.0), 2.2, "jk_beard", n=18, fine=1.8)


def junk():
    for f in (_soda, _rat, _water, _maraca, _cat, _frog, _duck, _eightball, _corn, _bulb, _roll, _gnome):
        f()
    return pivots_of("junk")
