# Themed sign carriers for the rebuilt small map (2026-12-10-small-map-redesign.md): one per
# building, each a new shape with its own neon or lamps. signs.py execs this file after
# signs_facade.py; it uses that file's helpers (sign_lamp, gooseneck, rivets) and FRONT. Each
# carrier mounts where wall does: origin on the facade, out to -Z, inside wall's envelope
# (x +-3.5, y -1.3 .. 1.6, z to -1.45).
# The style palette's glow swatches (neon_cyan, neon_pink, neon_red, glow_amber, exit_green).
EMIT.update({"neon_blue": (0.25, 0.95, 1.0), "neon_pink": (1.0, 0.25, 0.7), "neon_red": (1.0, 0.2, 0.16), "neon_amber": (1.0, 0.6, 0.1), "neon_green": (0.25, 1.0, 0.45)})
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


# Stroke letters for neon words (unit cell 1 x 1, x to the reader's right, y up).
STROKES = {
    "V": [[(0, 1), (0.5, 0), (1, 1)]],
    "A": [[(0, 0), (0.5, 1), (1, 0)], [(0.25, 0.45), (0.75, 0.45)]],
    "C": [[(1, 0.82), (0.72, 1), (0.28, 1), (0, 0.72), (0, 0.28), (0.28, 0), (0.72, 0), (1, 0.18)]],
    "N": [[(0, 0), (0, 1), (1, 0), (1, 1)]],
    "Y": [[(0, 1), (0.5, 0.5), (1, 1)], [(0.5, 0.5), (0.5, 0)]],
    "O": [[(0.28, 0), (0.72, 0), (1, 0.28), (1, 0.72), (0.72, 1), (0.28, 1), (0, 0.72), (0, 0.28), (0.28, 0)]],
    "E": [[(1, 1), (0, 1), (0, 0), (1, 0)], [(0, 0.5), (0.7, 0.5)]],
    "T": [[(0, 1), (1, 1)], [(0.5, 1), (0.5, 0)]],
    "S": [[(1, 0.82), (0.72, 1), (0.28, 1), (0, 0.78), (0.2, 0.55), (0.8, 0.45), (1, 0.22), (0.72, 0), (0.28, 0), (0, 0.18)]],
    "G": [[(1, 0.82), (0.72, 1), (0.28, 1), (0, 0.72), (0, 0.28), (0.28, 0), (0.72, 0), (1, 0.25), (1, 0.48), (0.55, 0.48)]],
    "P": [[(0, 0), (0, 1), (0.72, 1), (1, 0.8), (1, 0.62), (0.72, 0.45), (0, 0.45)]],
    "D": [[(0, 0), (0, 1), (0.6, 1), (1, 0.7), (1, 0.3), (0.6, 0), (0, 0)]],
    "I": [[(0.5, 0), (0.5, 1)]],
    "R": [[(0, 0), (0, 1), (0.72, 1), (1, 0.8), (1, 0.62), (0.72, 0.45), (0, 0.45)], [(0.5, 0.45), (1, 0)]],
    "W": [[(0, 1), (0.25, 0), (0.5, 0.7), (0.75, 0), (1, 1)]],
    "H": [[(0, 0), (0, 1)], [(1, 0), (1, 1)], [(0, 0.5), (1, 0.5)]],
    "L": [[(0, 1), (0, 0), (1, 0)]],
    "U": [[(0, 1), (0, 0.28), (0.28, 0), (0.72, 0), (1, 0.28), (1, 1)]],
    "M": [[(0, 0), (0, 1), (0.5, 0.35), (1, 1), (1, 0)]],
    "F": [[(1, 1), (0, 1), (0, 0)], [(0, 0.5), (0.7, 0.5)]],
    "X": [[(0, 0), (1, 1)], [(0, 1), (1, 0)]],
}


def neon_word(word, x_right, y0, w, h, pitch, z, mkey, dead=(), r=0.013, base="NeonWord", back=None):
    """A word in neon tubes, read from -Z: it starts at x_right (the reader's left) and runs
    towards -X, letters w x h on `pitch`. Letter indices in `dead` are dark glass. Returns each
    letter's center (x, y). With `back` (the z of the panel behind), every stroke stands on
    its own chrome post, so no letter hangs in the air."""
    mids = []
    for i, ch in enumerate(word):
        xr = x_right - i * pitch
        mids.append((xr - w / 2, y0 + h / 2))
        if ch == " ":
            continue
        k = "dark" if i in dead else mkey
        nm = base + ("Dead" if i in dead else "")
        seen = set()
        for line in STROKES[ch]:
            pts = [(xr - u * w, y0 + v * h) for (u, v) in line]
            if back is not None:
                tube("NeonPost", (pts[0][0], pts[0][1], back), (pts[0][0], pts[0][1], z), 0.008, "sg_chrome", 4)
            for j in range(len(pts) - 1):
                tube(nm, (pts[j][0], pts[j][1], z), (pts[j + 1][0], pts[j + 1][1], z), r, k, 6)
            for (x, y) in pts:  # one bead per bend, never two on one spot
                key = (round(x, 3), round(y, 3))
                if key not in seen:
                    seen.add(key)
                    ball(nm + "Bend", (x, y, z), r * 1.1, k, 3, 6)
    return mids


def _round_rect(x0, x1, y0, y1, r, n=4):
    pts = []
    for (cx, cy, a0) in ((x1 - r, y1 - r, 0.0), (x0 + r, y1 - r, math.pi / 2), (x0 + r, y0 + r, math.pi), (x1 - r, y0 + r, 1.5 * math.pi)):
        for k in range(n + 1):
            a = a0 + (math.pi / 2) * k / n
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def vacancy():
    """Motel: a painted name board with round corners in a white rim under an atomic starburst, a
    big yellow arrow full of bulbs pointing down at the door (some bulbs dead), and a NO VACANCY
    box in red neon under the board: NO dark, VACANCY lit and failing."""
    D = 0.1
    BX0, BX1, BY0, BY1 = -1.3, 2.4, 0.12, 1.1
    # the frame the pieces hang on
    for x in (-1.9, -0.6, 0.7, 1.9):
        box("BackPost", x - 0.04, x + 0.04, -0.75, 1.1, -0.04, 0.0, "steel_dk", collide=False)
    board = _round_rect(BX0, BX1, BY0, BY1, 0.16)
    hull("PaintBoard", [(x, y, z) for (x, y) in board for z in (-D, -0.04)], "paint", collide=False)
    outer, inner = _round_rect(BX0 + 0.04, BX1 - 0.04, BY0 + 0.04, BY1 - 0.04, 0.13), _round_rect(BX0 + 0.09, BX1 - 0.09, BY0 + 0.09, BY1 - 0.09, 0.09)
    for i in range(len(outer)):
        j = (i + 1) % len(outer)
        hull("Rim", [(x, y, z) for (x, y) in (outer[i], outer[j], inner[i], inner[j]) for z in (-D - 0.01, -D + 0.01)], "fh_white", collide=False)
    # the starburst on the board's corner: four long points and four short, a bulb at its heart
    SX, SY = BX1 - 0.25, BY1 + 0.12
    for k in range(8):
        a = math.pi * k / 4 + (0.0 if k % 2 == 0 else 0.0)
        L, wd = (0.42, 0.06) if k % 2 == 0 else (0.24, 0.045)
        ca, sa = math.cos(a), math.sin(a)
        r0 = 0.1  # the points stand round a hub and never overlap each other
        wd = min(wd, 0.038)
        pts = [(SX + ca * L, SY + sa * L), (SX + ca * r0 - sa * wd, SY + sa * r0 + ca * wd), (SX + ca * r0 + sa * wd, SY + sa * r0 - ca * wd)]
        hull("StarPoint", [(x, y, z) for (x, y) in pts for z in (-D - 0.05, -D - 0.02)], "hazard_y", collide=False)
    tube("StarHub", (SX, SY, -D - 0.012), (SX, SY, -D - 0.062), 0.112, "hazard_y", 8)
    tube("StarStem", (SX, SY, 0.0), (SX, SY, -D - 0.03), 0.03, "steel_dk", 6)
    ball("StarBulb", (SX, SY, -D - 0.08), 0.06, "bulb", 4, 8)
    sign_lamp((SX, SY, -D - 0.08), (SX, SY, -D), "warm", 1.6)
    # the arrow: a shaft and a head pointing down at the door, a yellow face in a dark tray, bulbs
    AX0, AX1 = -2.4, -1.5
    ACX = (AX0 + AX1) / 2
    shaft = [(ACX - 0.22, 1.5), (ACX + 0.22, 1.5), (ACX + 0.22, -0.2), (ACX - 0.22, -0.2)]
    head = [(AX0, -0.2), (AX1, -0.2), (ACX, -1.05)]
    hull("ArrowTray", [(x, y, z) for (x, y) in shaft for z in (-D, 0.0)], "steel_dk", collide=False)
    hull("ArrowTray", [(x, y, z) for (x, y) in head for z in (-D, 0.0)], "steel_dk", collide=False)
    hull("ArrowFace", [(ACX + (x - ACX) * 0.8, y - (0.09 if y > 1.0 else 0.0), z) for (x, y) in shaft for z in (-D - 0.017, -D + 0.01)], "hazard_y", collide=False)
    hull("ArrowFace", [(ACX + (x - ACX) * 0.82, -0.2 + (y + 0.2) * 0.82 - 0.03, z) for (x, y) in head for z in (-D - 0.017, -D + 0.01)], "hazard_y", collide=False)
    bulbs = [(ACX, 1.32 - 0.26 * k) for k in range(6)] + [(ACX - 0.24, -0.34), (ACX + 0.24, -0.34), (ACX, -0.42), (ACX, -0.7)]
    for i, (x, y) in enumerate(bulbs):
        deadb = i in (2, 7)
        tube("BulbCup", (x, y, -D - 0.012), (x, y, -D - 0.03), 0.05, "sg_chrome", 8)
        ball("BulbDead" if deadb else "Bulb", (x, y, -D - 0.05), 0.04, "dark" if deadb else "bulb", 4, 8)
    for i in (1, 4, 9):
        sign_lamp((bulbs[i][0], bulbs[i][1], -D - 0.05), (bulbs[i][0], bulbs[i][1], -D), "amber", 1.8)
    # NO VACANCY: a dark box under the board, the word in red neon standing off it
    VX0, VX1, VY0, VY1 = -1.3, 2.4, -0.62, -0.02
    vb = _round_rect(VX0, VX1, VY0, VY1, 0.08, 3)
    hull("VacancyBox", [(x, y, z) for (x, y) in vb for z in (-D + 0.01, -0.04)], "steel_dk", collide=False)
    ZN = -D - 0.07
    word = "NO VACANCY"
    mids = neon_word(word, VX1 - 0.22, VY0 + 0.14, 0.22, 0.32, 0.345, ZN, "neon_red", dead=(0, 1, 6), r=0.024, back=-D + 0.01)
    for i in (0, 4, 9):
        tube("NeonPost", (mids[i][0], VY0 + 0.1, -D + 0.01), (mids[i][0], VY0 + 0.1, ZN), 0.008, "sg_chrome", 4)
    sign_lamp((mids[4][0], mids[4][1], ZN), (mids[4][0], mids[4][1], -D), "red", 2.0, flicker=True)
    sign_lamp((mids[8][0], mids[8][1], ZN), (mids[8][0], mids[8][1], -D), "red", 2.0, flicker=True)
    # wear, the goosenecks over the board
    rivets([(x, y) for x in (BX0 + 0.25, BX1 - 0.25) for y in (BY0 + 0.2, BY1 - 0.2)], -D - 0.001, 0.024, "steel_dk")
    for (x, y, r_) in ((-0.6, 0.3, 0.05), (1.5, 0.92, 0.045), (0.4, 0.2, 0.04)):
        tube("Chip", (x, y, -D - 0.004), (x, y, -D + 0.001), r_, "rust", 9)
    for x in (-0.6, 1.9):
        box("RustRun", x - 0.02, x + 0.02, -1.0, -0.6, -0.006, -0.002, "rust", collide=False)
    for x in (-0.5, 1.2):
        box("LampFoot", x - 0.12, x + 0.12, BY1 - 0.02, BY1 + 0.05, -0.38, 0.0, "steel_dk", collide=False)
        gooseneck(x, BY1 + 0.05, -D, False, reach=1.1, rise=0.22)
    face(((BX0 + BX1) / 2, (BY0 + BY1) / 2, -D - 0.002), *FRONT, BX1 - BX0 - 0.5, BY1 - BY0 - 0.3)


def neon_line(pts, z, mkey, r=0.026, base="Neon", back=None):
    """A bent neon tube through pts (x, y) at depth z, a round bead at each bend. With `back` (the z
    of what is behind) it stands on a chrome post at its first point."""
    if back is not None:
        tube("NeonPost", (pts[0][0], pts[0][1], back), (pts[0][0], pts[0][1], z), 0.008, "sg_chrome", 4)
    for j in range(len(pts) - 1):
        tube(base, (pts[j][0], pts[j][1], z), (pts[j + 1][0], pts[j + 1][1], z), r, mkey, 6)
    seen = set()
    for (x, y) in pts:
        key = (round(x, 3), round(y, 3))
        if key not in seen:
            seen.add(key)
            ball(base + "Bend", (x, y, z), r * 1.1, mkey, 3, 6)


def coffee():
    """Diner: a red name board with round corners in a chrome rim, DINER in big neon letters on a
    dark panel under it, and beside them a neon coffee cup on its saucer with three curls of steam
    (one curl dead)."""
    D = 0.13   # deep enough to stand clear of the wall's chrome ribs (6 cm) and stripe
    for x in (-2.3, -0.6, 0.9, 2.2):
        box("BackPost", x - 0.04, x + 0.04, -0.85, 1.25, -0.085, 0.0, "steel_dk", collide=False)  # proud of the wall's stripe
    BX0, BX1, BY0, BY1 = -1.25, 2.6, 0.32, 1.3
    hull("PaintBoard", [(x, y, z) for (x, y) in _round_rect(BX0, BX1, BY0, BY1, 0.2) for z in (-D, -0.085)], "paint", collide=False)
    outer, inner = _round_rect(BX0 + 0.04, BX1 - 0.04, BY0 + 0.04, BY1 - 0.04, 0.17), _round_rect(BX0 + 0.09, BX1 - 0.09, BY0 + 0.09, BY1 - 0.09, 0.13)
    for i in range(len(outer)):
        j = (i + 1) % len(outer)
        hull("Rim", [(x, y, z) for (x, y) in (outer[i], outer[j], inner[i], inner[j]) for z in (-D - 0.012, -D + 0.01)], "sg_chrome", collide=False)
    # DINER on its dark panel
    PX0, PX1, PY0, PY1 = -1.25, 2.6, -0.62, 0.22
    hull("NeonPanel", [(x, y, z) for (x, y) in _round_rect(PX0, PX1, PY0, PY1, 0.1, 3) for z in (-D + 0.012, -0.085)], "steel_dk", collide=False)
    ZN = -D - 0.07
    mids = neon_word("DINER", PX1 - 0.42, PY0 + 0.16, 0.42, 0.52, 0.66, ZN, "neon_red", dead=(3,), r=0.032, back=-D + 0.012)
    for i in (0, 2, 4):
        tube("NeonPost", (mids[i][0], PY0 + 0.1, -D + 0.012), (mids[i][0], PY0 + 0.1, ZN), 0.008, "sg_chrome", 4)
    sign_lamp((mids[1][0], mids[1][1], ZN), (mids[1][0], mids[1][1], -D), "red", 2.2)
    sign_lamp((mids[4][0], mids[4][1], ZN), (mids[4][0], mids[4][1], -D), "red", 2.2, flicker=True)
    # the cup: a dark round panel, the saucer, the cup and its handle in amber, steam in green
    CX, CY = -2.3, 0.0
    hull("CupPanel", [(x, y, z) for (x, y) in _round_rect(CX - 0.85, CX + 0.85, -0.85, 1.5, 0.3, 4) for z in (-D + 0.012, -0.085)], "steel_dk", collide=False)
    ZC = -D - 0.06
    neon_line([(CX - 0.6, -0.6), (CX + 0.6, -0.6)], ZC, "neon_amber", back=-D + 0.012)                                         # saucer
    neon_line([(CX + 0.45, 0.15), (CX + 0.36, -0.42), (CX - 0.36, -0.42), (CX - 0.45, 0.15), (CX + 0.45, 0.15)], ZC, "neon_amber", back=-D + 0.012)
    neon_line([(CX - 0.45, 0.05), (CX - 0.66, 0.0), (CX - 0.7, -0.15), (CX - 0.6, -0.28), (CX - 0.4, -0.3)], ZC, "neon_amber")  # handle (reader's right, back=-D + 0.012)
    for k, dx in enumerate((-0.25, 0.0, 0.25)):
        pts = [(CX + dx + 0.06 * (1 if q % 2 else -1), 0.32 + 0.2 * q) for q in range(5)]
        neon_line(pts, ZC, "dark" if k == 2 else "neon_green", r=0.022, base="NeonDead" if k == 2 else "Neon", back=-D + 0.012)
    for (x, y) in ((CX - 0.5, -0.6), (CX + 0.5, -0.6), (CX, 0.15)):
        tube("NeonPost", (x, y, -D + 0.012), (x, y, ZC), 0.008, "sg_chrome", 4)
    sign_lamp((CX, -0.15, ZC), (CX, -0.15, -D), "amber", 1.8)
    sign_lamp((CX - 0.1, 0.75, ZC), (CX - 0.1, 0.75, -D), "green", 1.4)
    # wear and the goosenecks over the name
    rivets([(x, y) for x in (BX0 + 0.3, BX1 - 0.3) for y in (BY0 + 0.22, BY1 - 0.22)], -D - 0.001, 0.024, "steel_dk")
    for (x, y, r_) in ((-0.5, 0.5, 0.05), (1.9, 1.1, 0.045)):
        tube("Chip", (x, y, -D - 0.004), (x, y, -D + 0.001), r_, "rust", 9)
    for x in (0.0, 1.5):
        box("LampFoot", x - 0.12, x + 0.12, BY1 - 0.02, BY1 + 0.05, -0.38, 0.0, "steel_dk", collide=False)
        gooseneck(x, BY1 + 0.05, -D, False, reach=1.1, rise=0.22)
    face(((BX0 + BX1) / 2, (BY0 + BY1) / 2, -D - 0.002), *FRONT, BX1 - BX0 - 0.6, BY1 - BY0 - 0.3)


def wrench():
    """Gas station: a long low enamel board with round ends in a white rim, and at the reader's
    left a round emblem ringed in green neon with a neon wrench across it (amber). A red neon
    arrow under the board points at the open bay; its tail is dead."""
    D = 0.1
    for x in (-2.6, -0.9, 0.8, 2.6):
        box("BackPost", x - 0.04, x + 0.04, -0.5, 0.5, -0.04, 0.0, "steel_dk", collide=False)
    BX0, BX1, BY0, BY1 = -3.25, 1.75, -0.2, 0.55
    hull("PaintBoard", [(x, y, z) for (x, y) in _round_rect(BX0, BX1, BY0, BY1, 0.3, 5) for z in (-D, -0.04)], "paint", collide=False)
    outer, inner = _round_rect(BX0 + 0.04, BX1 - 0.04, BY0 + 0.04, BY1 - 0.04, 0.27, 5), _round_rect(BX0 + 0.09, BX1 - 0.09, BY0 + 0.09, BY1 - 0.09, 0.23, 5)
    for i in range(len(outer)):
        j = (i + 1) % len(outer)
        hull("Rim", [(x, y, z) for (x, y) in (outer[i], outer[j], inner[i], inner[j]) for z in (-D - 0.012, -D + 0.01)], "fh_white", collide=False)
    # the emblem
    EX, EY, ER = 2.6, 0.0, 0.58
    tube("Emblem", (EX, EY, -0.04), (EX, EY, -D - 0.02), ER, "steel_dk", 24)
    tube("EmblemFace", (EX, EY, -D), (EX, EY, -D - 0.032), ER - 0.1, "fh_white", 24)
    ZN = -D - 0.08
    ring_pts = [(EX + (ER - 0.05) * math.cos(2 * math.pi * k / 16), EY + (ER - 0.05) * math.sin(2 * math.pi * k / 16)) for k in range(17)]
    neon_line(ring_pts, ZN, "neon_green", r=0.022, base="NeonRing")
    # the wrench: a shaft on the diagonal, an open jaw at the top, a ring at the foot
    ca, sa = math.cos(math.radians(40)), math.sin(math.radians(40))
    def P(u, v):
        return (EX + u * ca - v * sa, EY + u * sa + v * ca)
    neon_line([P(-0.2, 0.0), P(-0.27, 0.07), P(-0.36, 0.07), P(-0.4, 0.0), P(-0.36, -0.07), P(-0.27, -0.07), P(-0.2, 0.0),
               P(0.2, 0.0), P(0.26, 0.1), P(0.36, 0.1)], ZN - 0.02, "neon_amber", r=0.022, base="NeonWrench")
    neon_line([P(0.225, -0.045), P(0.26, -0.1), P(0.36, -0.1)], ZN - 0.02, "neon_amber", r=0.022, base="NeonWrench")
    for (x, y) in (P(0.0, 0.0), (EX, EY + ER - 0.05), (EX, EY - ER + 0.05)):
        tube("NeonPost", (x, y, -D - 0.032), (x, y, ZN), 0.008, "sg_chrome", 4)
    sign_lamp((EX, EY, ZN), (EX, EY, -D), "green", 1.6)
    sign_lamp((EX + 0.05, EY + 0.05, ZN - 0.02), (EX, EY, -D), "amber", 1.6)
    # the arrow under the board, pointing to the reader's left (the open bay)
    AY = -0.38
    hull("ArrowTray", [(x, y, z) for (x, y) in _round_rect(-1.4, 1.7, AY - 0.16, BY0 + 0.02, 0.06, 3) for z in (-D + 0.012, -0.045)], "steel_dk", collide=False)
    AB = -D + 0.012
    neon_line([(-1.2, AY), (0.12, AY)], ZN, "dark", r=0.02, base="NeonDead", back=AB)
    neon_line([(0.2, AY), (1.5, AY), (1.28, AY + 0.11)], ZN, "neon_red", r=0.02, base="NeonArrow", back=AB)
    neon_line([(1.28, AY - 0.11), (1.455, AY - 0.022)], ZN, "neon_red", r=0.02, base="NeonArrow", back=AB)
    sign_lamp((0.9, AY, ZN), (0.9, AY, -D), "red", 1.8, flicker=True)
    rivets([(x, y) for x in (BX0 + 0.4, BX1 - 0.4) for y in (BY0 + 0.16, BY1 - 0.16)], -D - 0.001, 0.024, "steel_dk")
    for (x, y, r_) in ((-2.2, 0.38, 0.05), (0.9, -0.05, 0.045), (-0.4, 0.42, 0.04)):
        tube("Chip", (x, y, -D - 0.004), (x, y, -D + 0.001), r_, "rust", 9)
    face(((BX0 + BX1) / 2, (BY0 + BY1) / 2, -D - 0.002), *FRONT, BX1 - BX0 - 0.8, BY1 - BY0 - 0.24)


def bubbles():
    """Laundromat: a painted name board with round ends in a white rim, and at the reader's left
    a cluster of soap bubbles in neon rings rising off its corner (blue and pink, each with a
    small highlight arc; one ring dead). A wavy blue water line runs under the board."""
    D = 0.1
    for x in (-2.6, -0.9, 0.8, 2.6):
        box("BackPost", x - 0.04, x + 0.04, -0.56, 0.6, -0.04, 0.0, "steel_dk", collide=False)
    BX0, BX1, BY0, BY1 = -3.25, 1.7, -0.25, 0.55
    hull("PaintBoard", [(x, y, z) for (x, y) in _round_rect(BX0, BX1, BY0, BY1, 0.3, 5) for z in (-D, -0.04)], "paint", collide=False)
    outer, inner = _round_rect(BX0 + 0.04, BX1 - 0.04, BY0 + 0.04, BY1 - 0.04, 0.27, 5), _round_rect(BX0 + 0.09, BX1 - 0.09, BY0 + 0.09, BY1 - 0.09, 0.23, 5)
    for i in range(len(outer)):
        j = (i + 1) % len(outer)
        hull("Rim", [(x, y, z) for (x, y) in (outer[i], outer[j], inner[i], inner[j]) for z in (-D - 0.012, -D + 0.01)], "fh_white", collide=False)
    ZN = -D - 0.07
    BUB = ((2.45, -0.35, 0.36, "neon_blue"), (3.0, 0.2, 0.24, "neon_pink"), (2.3, 0.4, 0.17, "neon_blue"), (2.85, 0.7, 0.11, "dark"), (2.05, 0.75, 0.08, "neon_pink"))
    for k, (cx, cy, rad, mk) in enumerate(BUB):
        tube("BubbleBack", (cx, cy, -0.04), (cx, cy, -D + 0.004 * k), rad + 0.07, "steel_dk", 20)
        n = 14 if rad > 0.15 else 10
        pts = [(cx + rad * math.cos(2 * math.pi * q / n), cy + rad * math.sin(2 * math.pi * q / n)) for q in range(n + 1)]
        neon_line(pts, ZN, mk, r=0.02 if rad > 0.15 else 0.015, base="NeonDead" if mk == "dark" else "NeonBubble")
        if rad > 0.15:  # the highlight
            arc = [(cx + rad * 0.6 * math.cos(a), cy + rad * 0.6 * math.sin(a)) for a in (2.0, 2.4, 2.8)]
            neon_line(arc, ZN, "dark" if mk == "dark" else mk, r=0.012, base="NeonBubble", back=-D + 0.004 * k)
        tube("NeonPost", (cx, cy - rad, -D + 0.004 * k), (cx, cy - rad, ZN), 0.008, "sg_chrome", 4)
    sign_lamp((2.45, -0.35, ZN), (2.45, -0.35, -D), "cyan", 1.8)
    sign_lamp((3.0, 0.2, ZN), (3.0, 0.2, -D), "pink", 1.5, flicker=True)
    # the water line
    wave = [(-3.0 + 0.4 * q, -0.5 + (0.07 if q % 2 else -0.07)) for q in range(12)]
    neon_line(wave, ZN, "neon_blue", r=0.018, base="NeonWave")
    for x in (-2.6, -0.6, 1.0):
        tube("NeonPost", (x, -0.57, -0.04), (x, -0.57, ZN), 0.008, "sg_chrome", 4)
    sign_lamp((-1.0, -0.5, ZN), (-1.0, -0.5, -D), "cyan", 2.2)
    rivets([(x, y) for x in (BX0 + 0.4, BX1 - 0.4) for y in (BY0 + 0.16, BY1 - 0.16)], -D - 0.001, 0.024, "steel_dk")
    for (x, y, r_) in ((-2.2, 0.38, 0.05), (0.9, -0.05, 0.045), (-0.4, 0.42, 0.04)):
        tube("Chip", (x, y, -D - 0.004), (x, y, -D + 0.001), r_, "rust", 9)
    face(((BX0 + BX1) / 2, (BY0 + BY1) / 2, -D - 0.002), *FRONT, BX1 - BX0 - 0.8, BY1 - BY0 - 0.24)


def rialto():
    """Cinema: a tall painted blade at the reader's right with RIALTO stacked down it in red neon
    inside a pink neon border and a row of bulbs each side (some dead), and beside it a painted
    board with round ends in a chrome rim, bulbs along its top and bottom, a blue neon line under."""
    D = 0.1
    for x in (-0.6, 1.0, 2.3):
        box("BackPost", x - 0.04, x + 0.04, -0.6, 0.6, -0.04, 0.0, "steel_dk", collide=False)
    # The blade stands 24 cm off the wall on three bracket arms, clear of the wall's bands and
    # the cornice's lip (19 cm), so it passes in front of them instead of through them.
    LX0, LX1, LY0, LY1 = -2.75, -1.55, -1.32, 1.56
    BB, BF = -0.24, -0.36          # the blade's back and front
    CXL = (LX0 + LX1) / 2
    for y in (-1.0, -0.1, 0.6):
        box("BladePlate", CXL - 0.3, CXL + 0.3, y - 0.09, y + 0.09, -0.045, 0.0, "steel_dk", collide=False)
        for x in (CXL - 0.22, CXL + 0.22):
            box("BladeArm", x - 0.025, x + 0.025, y - 0.025, y + 0.025, BB - 0.02, -0.045, "steel_dk", collide=False)
            tube("BladeBrace", (x, y - 0.3, BB - 0.01), (x, y - 0.03, -0.05), 0.014, "steel_dk", 5)
            ball("BladeBolt", (x, y + 0.06, -0.049), 0.016, "sg_chrome", 3, 6)
    hull("PaintBlade", [(x, y, z) for (x, y) in _round_rect(LX0, LX1, LY0, LY1, 0.25, 5) for z in (BF, BB)], "paint", collide=True)
    hull("BladeBack", [(x, y, z) for (x, y) in _round_rect(LX0 + 0.05, LX1 - 0.05, LY0 + 0.05, LY1 - 0.05, 0.2, 5) for z in (BB + 0.012, BB - 0.02)], "steel_dk", collide=False)
    outer, inner = _round_rect(LX0 + 0.02, LX1 - 0.02, LY0 + 0.02, LY1 - 0.02, 0.23, 5), _round_rect(LX0 + 0.06, LX1 - 0.06, LY0 + 0.06, LY1 - 0.06, 0.19, 5)
    for i in range(len(outer)):
        j = (i + 1) % len(outer)
        hull("BladeRim", [(x, y, z) for (x, y) in (outer[i], outer[j], inner[i], inner[j]) for z in (BF - 0.012, BF + 0.01)], "sg_chrome", collide=False)
    tube("BladeConduit", (CXL + 0.4, -1.1, -0.02), (CXL + 0.4, -1.1, BB + 0.01), 0.018, "steel_dk", 6)
    box("BladeBox", CXL + 0.3, CXL + 0.5, -1.3, -1.06, -0.07, 0.0, "steel_dk", collide=False)
    ZN = BF - 0.07
    for i, ch in enumerate("RIALTO"):
        y0 = 1.02 - 0.42 * i
        neon_word(ch, CXL + 0.17, y0, 0.34, 0.32, 0.5, ZN, "neon_red", dead=((0,) if i == 3 else ()), r=0.026, base="NeonWord%d" % i, back=BF)
    neon_line([(LX0 + 0.34, LY1 - 0.13), (LX1 - 0.34, LY1 - 0.13)], ZN, "neon_pink", r=0.016, base="NeonCap", back=BF)
    neon_line([(LX0 + 0.34, LY0 + 0.13), (LX1 - 0.34, LY0 + 0.13)], ZN, "neon_pink", r=0.016, base="NeonFoot", back=BF)
    for k in range(12):
        y = LY0 + 0.3 + 0.21 * k
        for x in (LX0 + 0.16, LX1 - 0.16):
            dead = (k * 7 + (3 if x < CXL else 0)) % 5 == 0
            tube("BulbCup", (x, y, BF + 0.005), (x, y, BF - 0.02), 0.05, "sg_chrome", 8)
            ball("BladeBulb", (x, y, BF - 0.045), 0.04, "dark" if dead else "neon_amber", 3, 8)
    sign_lamp((CXL, 0.9, ZN), (CXL, 0.9, BF), "red", 2.0)
    sign_lamp((CXL, -0.6, ZN), (CXL, -0.6, BF), "red", 2.0, flicker=True)
    BX0, BX1, BY0, BY1 = -1.35, 2.75, -0.42, 0.48
    hull("PaintBoard", [(x, y, z) for (x, y) in _round_rect(BX0, BX1, BY0, BY1, 0.3, 5) for z in (-D, -0.04)], "paint", collide=False)
    outer, inner = _round_rect(BX0 + 0.04, BX1 - 0.04, BY0 + 0.04, BY1 - 0.04, 0.27, 5), _round_rect(BX0 + 0.09, BX1 - 0.09, BY0 + 0.09, BY1 - 0.09, 0.23, 5)
    for i in range(len(outer)):
        j = (i + 1) % len(outer)
        hull("Rim", [(x, y, z) for (x, y) in (outer[i], outer[j], inner[i], inner[j]) for z in (-D - 0.012, -D + 0.01)], "sg_chrome", collide=False)
    for k in range(13):
        x = BX0 + 0.4 + 0.275 * k
        for (y, off) in ((BY1 + 0.1, 0), (BY0 - 0.1, 2)):
            tube("BulbCup", (x, y, -0.04), (x, y, -0.07), 0.05, "sg_chrome", 8)
            ball("BoardBulb", (x, y, -0.095), 0.04, "dark" if (k + off) % 4 == 0 else "neon_amber", 3, 8)
    sign_lamp((0.7, BY1 + 0.1, -0.12), (0.7, 0.0, -D), "warm", 2.4)
    neon_line([(BX0 + 0.3, BY0 - 0.27), (BX1 - 0.3, BY0 - 0.27)], -0.11, "neon_blue", r=0.018, base="NeonUnder")
    for x in (BX0 + 0.5, 0.7, BX1 - 0.5):
        tube("NeonPost", (x, BY0 - 0.31, -0.04), (x, BY0 - 0.31, -0.11), 0.008, "sg_chrome", 4)
    sign_lamp((0.7, BY0 - 0.27, -0.11), (0.7, BY0 - 0.27, -0.04), "cyan", 2.0)
    rivets([(x, y) for x in (BX0 + 0.4, BX1 - 0.4) for y in (BY0 + 0.16, BY1 - 0.16)], -D - 0.001, 0.024, "steel_dk")
    for (x, y, r_) in ((-0.7, 0.3, 0.05), (2.0, -0.2, 0.045)):
        tube("Chip", (x, y, -D - 0.004), (x, y, -D + 0.001), r_, "rust", 9)
    face(((BX0 + BX1) / 2, (BY0 + BY1) / 2, -D - 0.002), *FRONT, BX1 - BX0 - 0.8, BY1 - BY0 - 0.24)


SMALL = {"firehouse": firehouse, "vacancy": vacancy, "coffee": coffee, "wrench": wrench, "bubbles": bubbles, "rialto": rialto}
