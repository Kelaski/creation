# Themed sign carriers for the rebuilt small map (2026-12-10-small-map-redesign.md): one per
# building, each a new shape with its own neon or lamps. signs.py execs this file after
# signs_facade.py; it uses that file's helpers (sign_lamp, gooseneck, rivets) and FRONT. Each
# carrier mounts where wall does: origin on the facade, out to -Z, inside wall's envelope
# (x +-3.5, y -1.3 .. 1.6, z to -1.45).
EMIT.update({"neon_red": (1.0, 0.16, 0.1), "neon_amber": (1.0, 0.62, 0.16), "neon_green": (0.3, 1.0, 0.45)})
COLORS.update(roles({"fh_red": "red", "fh_red_dk": "red_dk", "fh_white": "trim_white", "fh_brass": "brass"}))


def _stadium(W, H, n=10):
    """Outline of a board W half-wide, H half-high with round ends (counter-clockwise)."""
    pts = []
    for (sx, a0) in ((1, -math.pi / 2), (-1, math.pi / 2)):
        for k in range(n + 1):
            a = a0 + math.pi * k / n
            pts.append((sx * (W - H) + H * math.cos(a), H * math.sin(a)))
    return pts


def _outline_tubes(base, pts, z, r, mkey, dead=(), dead_key="dark", closed=True):
    """Tubes along an outline with a ball at each bend; segments in `dead` take dead_key."""
    n = len(pts)
    for i in range(n if closed else n - 1):
        a, b = pts[i], pts[(i + 1) % n]
        k = dead_key if i in dead else mkey
        tube(base + ("Dead" if i in dead else ""), (a[0], a[1], z), (b[0], b[1], z), r, k, 8)
        ball(base + "Bend", (a[0], a[1], z), r, k, 4, 8)


def firehouse():
    """Fire station: a red enamel name board with round ends in a white rim, red neon standing
    off round it (one run dead), a shield crest over its middle with a crossed brass axe and pike
    pole, a brass bell on a bracket at the left end, two gooseneck lamps, chips and rust."""
    W, H, D = 2.7, 0.42, 0.08
    for y in (0.22, -0.22):
        box("BackRail", -W + 0.5, W - 0.5, y - 0.04, y + 0.04, -0.03, 0.0, "steel_dk", collide=False)
    board = _stadium(W, H)
    hull("PaintBoard", [(x, y, z) for (x, y) in board for z in (-D, -0.03)], "paint", collide=False)
    # the white rim: a ring of short pieces just inside the edge, 1 cm proud of the enamel
    outer, inner = _stadium(W - 0.04, H - 0.04), _stadium(W - 0.09, H - 0.09)
    for i in range(len(outer)):
        j = (i + 1) % len(outer)
        hull("Rim", [(x, y, z) for (x, y) in (outer[i], outer[j], inner[i], inner[j]) for z in (-D - 0.01, -D + 0.01)], "fh_white", collide=False)
    # red neon on posts, standing off round the board so it lights the face
    ZN = -D - 0.13
    neon = _stadium(W + 0.1, H + 0.1, 8)
    dead = (11, 12, 13)
    _outline_tubes("Neon", neon, ZN, 0.022, "neon_red", dead)
    for i in (0, 3, 6, 9, 12, 15):
        tube("NeonPost", (neon[i][0], neon[i][1], -0.02), (neon[i][0], neon[i][1], ZN), 0.01, "sg_chrome", 5)
    for i in (2, 6, 16):
        sign_lamp((neon[i][0], neon[i][1], ZN), (neon[i][0] * 0.8, 0.0, -D), "red", 2.4)
    box("NeonBox", W - 0.5, W - 0.1, -H - 0.36, -H - 0.14, -0.14, 0.0, "steel_dk", collide=False)  # the transformer
    tube("NeonLead", (W - 0.3, -H - 0.14, -0.07), (neon[17][0], neon[17][1], ZN), 0.012, "dark", 5)
    # the shield crest over the middle: white edge, red field, a brass boss, crossed axe and pike
    CY = H + 0.54
    shield = [(x * 0.82, y * 0.9) for (x, y) in ((-0.45, 0.5), (0.45, 0.5), (0.47, 0.15), (0.4, -0.15), (0.25, -0.38), (0.0, -0.52), (-0.25, -0.38), (-0.4, -0.15), (-0.47, 0.15))]
    hull("ShieldEdge", [(x * 1.1, CY + y * 1.08, z) for (x, y) in shield for z in (-D - 0.03, 0.0)], "fh_white", collide=False)
    hull("ShieldField", [(x, CY + y, z) for (x, y) in shield for z in (-D - 0.05, -D - 0.02)], "fh_red_dk", collide=False)
    for (roll, mk) in ((40.0, "fh_brass"), (-40.0, "fh_brass")):
        obox("ShieldTool", (0.0, CY, -D - 0.06 - (0.012 if roll > 0 else 0.0)), (0.022, 0.36, 0.012), mk, roll=roll)
    for (sx, kind) in ((-1, "axe"), (1, "pike")):
        tx, ty = sx * 0.36 * math.sin(math.radians(40)), CY + 0.36 * math.cos(math.radians(40))
        if kind == "axe":
            hull("AxeHead", [(tx + dx, ty + dy, z) for (dx, dy) in ((0.0, 0.07), (0.0, -0.09), (-0.17, 0.02), (-0.15, -0.14)) for z in (-D - 0.09, -D - 0.062)], "sg_chrome", collide=False)
        else:
            hull("PikeHead", [(tx + dx, ty + dy, z) for (dx, dy) in ((-0.03, -0.05), (0.04, -0.03), (0.05, 0.1), (0.14, -0.02)) for z in (-D - 0.085, -D - 0.062)], "sg_chrome", collide=False)
    tube("ShieldBossRim", (0.0, CY, -D - 0.05), (0.0, CY, -D - 0.1), 0.14, "fh_brass", 16)
    tube("ShieldBoss", (0.0, CY, -D - 0.1), (0.0, CY, -D - 0.112), 0.105, "fh_red", 16)
    rivets([(-0.3, CY + 0.38), (0.3, CY + 0.38), (0.0, CY - 0.4)], -D - 0.05, 0.02, "sg_chrome")
    # the bell: a wall plate, a curled bracket, the bell under it with its clapper and a pull chain
    BX = -W - 0.42
    box("BellPlate", BX - 0.09, BX + 0.09, 0.05, 0.6, -0.03, 0.0, "steel_dk", collide=False)
    tube("BellArm", (BX, 0.5, -0.03), (BX, 0.56, -0.42), 0.022, "steel_dk", 8)
    tube("BellBrace", (BX, 0.12, -0.03), (BX, 0.5, -0.3), 0.016, "steel_dk", 6)
    ball("BellCurl", (BX, 0.56, -0.42), 0.035, "steel_dk", 4, 8)
    tube("BellYoke", (BX, 0.56, -0.42), (BX, 0.44, -0.42), 0.02, "fh_brass", 6)
    ball("BellCrown", (BX, 0.4, -0.42), 0.085, "fh_brass", 5, 12)
    for (y0, y1, r) in ((0.4, 0.3, 0.1), (0.3, 0.2, 0.13), (0.2, 0.15, 0.165), (0.15, 0.13, 0.185)):
        tube("Bell", (BX, y0, -0.42), (BX, y1, -0.42), r, "fh_brass", 14)
    tube("BellClapperRod", (BX, 0.2, -0.42), (BX + 0.02, 0.08, -0.42), 0.008, "steel_dk", 5)
    ball("BellClapper", (BX + 0.02, 0.07, -0.42), 0.035, "steel_dk", 4, 8)
    tube("BellChain", (BX + 0.02, 0.05, -0.42), (BX + 0.05, -0.45, -0.4), 0.006, "sg_chrome", 4)
    ball("BellPull", (BX + 0.05, -0.47, -0.4), 0.03, "fh_red", 4, 8)
    # wear: chips rusting through the enamel, rust runs under the bolts
    rivets([(s * (W - 0.6), y) for s in (-1, 1) for y in (0.22, -0.22)], -D - 0.001, 0.026, "steel_dk")
    for (x, y, r) in ((-1.5, -0.3, 0.06), (1.9, 0.27, 0.05), (0.9, -0.33, 0.04), (-2.2, 0.1, 0.045)):
        tube("Chip", (x, y, -D - 0.004), (x, y, -D + 0.001), r, "rust", 9)
    for x in (-2.1, 2.1):
        box("RustRun", x - 0.02, x + 0.02, -H - 0.3, -H + 0.05, -0.006, -0.002, "rust", collide=False)
    for (x, dead_lamp) in ((-1.55, False), (1.55, False)):
        box("LampFoot", x - 0.12, x + 0.12, H - 0.02, H + 0.05, -0.38, 0.0, "steel_dk", collide=False)
        gooseneck(x, H + 0.05, -D, dead_lamp, reach=1.2)
    face((0.0, 0.0, -D - 0.002), *FRONT, 2 * W - 1.4, 2 * H - 0.28)


SMALL = {"firehouse": firehouse}
