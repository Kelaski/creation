# Facade sign carriers (2026-12-10-small-map-redesign.md, Q2): one sign shape per building on the
# medium and large maps, so the library's stone panel (wall) stops repeating. signs.py execs this
# file; it uses signs.py's helpers and FRONT. Each carrier mounts where wall does: origin on the
# facade, out to -Z, inside wall's envelope (x +-3.5, y -1.3 .. 1.6, z to -1.45).
# Their lamps carry a SignLamp empty in the glass: SignCarrier makes each a tod_neon spot aimed at
# the face, so the light comes from the fixture itself.
COLORS.update(roles({"gilt": "brass", "verdigris": "trim_green", "enamel_w": "trim_white", "tile_a": "denim",
                     "tile_b": "trim_white", "px_pink": "pink", "px_yellow": "yellow", "px_blue": "blue",
                     "hazard_y": "yellow", "sg_red": "red", "sg_maroon": "red_dk", "sg_chrome": "chrome",
                     "sg_paper": "paper"}))


def sign_lamp(p, aim, tint="warm", omni=0.0, flicker=False):
    """A SignLamp empty at p (inside a lamp's glass). SignCarrier makes it a spot aimed at `aim`
    on the face, or (omni > 0: bulb rows and neon lying on the face) an omni of that range.
    tint: warm, pink or cyan."""
    o = empty(_name("SignLamp"), p)
    o["aim"] = [round(float(v), 3) for v in aim]
    o["tint"] = tint
    o["omni"] = float(omni)
    if flicker:
        o["flicker"] = 1.0  # a failing lamp: SignCarrier gives its light the FlickerLight script
    return o


def gooseneck(x, y0, aim_z, dead=False, reach=1.3, rise=0.25):
    """wall()'s kind of lamp: a plate on a top at y0 (which must reach z -0.35), an arm up and
    out, a head turned back down at the face, the glass on its mouth with the SignLamp in it."""
    box("LampPlate", x - 0.08, x + 0.08, y0, y0 + 0.03, -0.35, -0.15, "steel_dk", collide=False)
    tube("LampArm", (x, y0 + 0.03, -0.25), (x, y0 + rise, -0.7), 0.025, "steel_dk", 8)
    tube("LampArm", (x, y0 + rise, -0.7), (x, y0 + rise - 0.03, -reach), 0.025, "steel_dk", 8)
    ball("LampElbow", (x, y0 + rise, -0.7), 0.03, "steel_dk", 4, 8)
    obox("Lamp", (x, y0 + rise - 0.09, -reach - 0.06), (0.11, 0.1, 0.12), "steel_dk", pitch=-45.0)
    g = (x, y0 + rise - 0.168, -reach + 0.018)
    obox("LampGlass", g, (0.08, 0.01, 0.08), "dark" if dead else "bulb", pitch=-45.0)
    if not dead:
        sign_lamp(g, (x, 0.0, aim_z))


def uplight(x, y0, aim, dead=False):
    """A small floodlight on a wall bracket under a sign, at (x, y0), tilted up at the face."""
    box("UpBracket", x - 0.04, x + 0.04, y0 - 0.03, y0 + 0.03, -0.95, 0.0, "steel_dk", collide=False)
    obox("UpLamp", (x, y0 + 0.07, -0.95), (0.1, 0.07, 0.09), "steel_dk", pitch=35.0)
    g = (x, y0 + 0.127, -0.91)
    obox("UpGlass", g, (0.075, 0.008, 0.065), "dark" if dead else "bulb", pitch=35.0)
    if not dead:
        sign_lamp(g, aim)


def rivets(pts, z, r=0.022, mkey="steel"):
    for (x, y) in pts:
        tube("RivetStem", (x, y, z + 0.004), (x, y, z - 0.012), r * 0.6, mkey, 8)
        ball("Rivet", (x, y, z - 0.012), r, mkey, 4, 8)


def frieze():
    """Courthouse: a carved entablature band between two triglyph blocks, guttae under, a stepped
    cornice with a broken end, scroll brackets, a crack and moss."""
    W, H, D = 3.2, 0.5, 0.24
    box("Band", -W, W, -H, H, -D, 0.0, "stone", collide=False)
    box("PaintField", -W + 0.62, W - 0.62, -H + 0.1, H - 0.1, -D - 0.035, -D, "paint", collide=False)
    for s in (-1, 1):
        x = s * (W - 0.3)
        box("Triglyph", x - 0.26, x + 0.26, -H, H, -D - 0.08, -D, "stone", collide=False)
        for k in (-1, 0, 1):
            box("Glyph", x + k * 0.16 - 0.035, x + k * 0.16 + 0.035, -H + 0.08, H - 0.06, -D - 0.1, -D - 0.08, "stone_dk", collide=False)
        box("Regula", x - 0.28, x + 0.28, -H - 0.06, -H, -D - 0.1, 0.0, "stone", collide=False)
        for k in range(5):
            gx = x - 0.2 + k * 0.1
            tube("Gutta", (gx, -H - 0.06, -D - 0.04), (gx, -H - 0.13, -D - 0.04), 0.028, "stone_dk", 10)
        hull("Scroll", [(x + dx, y, z) for dx in (-0.14, 0.14) for (y, z) in ((-H - 0.06, 0.0), (-H - 0.06, -D - 0.02), (-H - 0.6, 0.0), (-H - 0.3, -D + 0.06))], "stone_dk", collide=False)
        tube("ScrollEye", (x - 0.15, -H - 0.2, -0.12), (x + 0.15, -H - 0.2, -0.12), 0.07, "stone", 12)
    # cornice: three stepped courses, the right end broken off short, a lump left on the regula
    box("Cornice", -W - 0.06, W + 0.06, H, H + 0.08, -D - 0.1, 0.0, "stone", collide=False)
    box("Cornice", -W - 0.14, W - 0.5, H + 0.08, H + 0.17, -D - 0.2, 0.0, "stone", collide=False)
    box("Cornice", -W - 0.2, W - 0.75, H + 0.17, H + 0.24, -D - 0.38, 0.0, "stone_dk", collide=False)
    blob("Chunk", (W - 0.25, H + 0.08, -D * 0.5), 0.1, "stone", 3, squash=0.7)
    for i in range(20):
        x = -W + 0.02 + i * 0.3
        if x > W - 0.6 or i == 7:
            continue
        box("Dentil", x - 0.07, x + 0.07, H - 0.075, H, -D - 0.085, -D - 0.035, "stone_dk", collide=False)
    crack = [(W - 0.66, H - 0.1), (W - 0.78, H - 0.3), (W - 0.72, H - 0.47), (W - 0.86, H - 0.66), (W - 0.8, -H + 0.1)]
    ribbon("Crack", crack, -D - 0.04, 0.02, "dark")
    for i in range(7):
        x = -W + 0.7 + i * 0.12
        obox("Moss", (x, H - 0.16 - 0.05 * (i % 3), -D - 0.04), (0.06, 0.1 + 0.04 * (i % 2), 0.008), "moss", roll=7.0 * (i - 3))
    for x in (-1.9, -0.4, 1.1):
        box("Dropping", x - 0.025, x + 0.025, H - 0.42, H - 0.11, -D - 0.042, -D - 0.036, "dropping", collide=False)
    for (x, dead) in ((-1.7, False), (0.0, True), (1.7, False)):
        gooseneck(x, H + 0.24, -D, dead)
    face((0.0, 0.0, -D - 0.037), *FRONT, 2 * (W - 0.62) - 0.12, 2 * (H - 0.1) - 0.08)


def pediment():
    """Central library: a name band under a triangular gable, an open-book medallion in the
    tympanum, raking cornices, an urn on the apex and one fallen from the left corner."""
    W, H, D = 3.0, 0.42, 0.22
    box("Band", -W, W, -H, H, -D, 0.0, "stone", collide=False)
    box("PaintField", -W + 0.14, W - 0.14, -H + 0.09, H - 0.09, -D - 0.03, -D, "paint", collide=False)
    box("Ledge", -W - 0.12, W + 0.12, H, H + 0.09, -D - 0.16, 0.0, "stone", collide=False)
    box("Sill", -W - 0.08, W + 0.08, -H - 0.07, -H, -D - 0.08, 0.0, "stone", collide=False)
    AP = 0.85  # apex height over the ledge
    y0 = H + 0.09
    hull("Tympanum", [(x, y, z) for (x, y) in ((-W, y0), (W, y0), (0.0, y0 + AP)) for z in (-D + 0.04, 0.0)], "white", collide=False)
    ang = math.degrees(math.atan2(AP, W))
    L = math.hypot(AP, W)
    for s in (-1, 1):
        obox("Rake", (s * W * 0.5, y0 + AP * 0.5 + 0.05, -D * 0.5 - 0.08), (L * 0.5 + 0.06, 0.055, D * 0.5 + 0.08), "stone", roll=-s * ang)
    tube("Medallion", (0.0, y0 + 0.3, -D + 0.04), (0.0, y0 + 0.3, -D - 0.02), 0.24, "stone_dk", 20)
    tube("MedallionRim", (0.0, y0 + 0.3, -D - 0.02), (0.0, y0 + 0.3, -D - 0.04), 0.2, "stone", 20)
    for s in (-1, 1):  # the open book
        obox("Page", (s * 0.075, y0 + 0.3, -D - 0.05), (0.07, 0.09, 0.012), "white", yaw=s * 14.0)
    box("Spine", -0.012, 0.012, y0 + 0.2, y0 + 0.4, -D - 0.062, -D - 0.04, "stone_dk", collide=False)
    # urns: one on the apex, the right corner's too; the left one fell (a stump on its plinth)
    for (x, y, there) in ((0.0, y0 + AP + 0.06, True), (W - 0.1, y0 + 0.02, True), (-W + 0.1, y0 + 0.02, False)):
        box("Plinth", x - 0.1, x + 0.1, y, y + 0.08, -D - 0.1, -D + 0.1, "stone", collide=False)
        if there:
            tube("UrnFoot", (x, y + 0.08, -D), (x, y + 0.14, -D), 0.045, "stone_dk", 12)
            ball("Urn", (x, y + 0.24, -D), 0.11, "stone", 6, 12)
            tube("UrnNeck", (x, y + 0.32, -D), (x, y + 0.38, -D), 0.06, "stone_dk", 12)
        else:
            obox("UrnStump", (x + 0.02, y + 0.1, -D), (0.05, 0.025, 0.05), "stone_dk", roll=10.0)
    for i in range(6):
        x = -W + 0.3 + i * 0.14
        obox("Moss", (x, y0 + 0.03 + 0.02 * (i % 2), -D - 0.165), (0.07, 0.035, 0.008), "moss", roll=6.0 * (i - 2))
    for x in (-1.2, 0.5, 2.0):
        box("Dropping", x - 0.025, x + 0.025, H - 0.38, H - 0.1, -D - 0.037, -D - 0.031, "dropping", collide=False)
    for (x, dead) in ((-1.5, False), (0.0, True), (1.5, False)):
        uplight(x, -H - 0.3, (x, 0.0, -D), dead)
    face((0.0, 0.0, -D - 0.032), *FRONT, 2 * (W - 0.14) - 0.12, 2 * (H - 0.09) - 0.06)


def brass():
    """Bank: a brass plate on dark stone, a moulded border, rosette bolts (one gone, its hole
    weeping verdigris), laurel sprigs at the ends, a picture light along the top."""
    W, H, D = 2.7, 0.55, 0.12
    box("Backer", -W - 0.18, W + 0.18, -H - 0.18, H + 0.18, -D, 0.0, "steel_dk", collide=False)
    box("PaintPlate", -W, W, -H, H, -D - 0.04, -D, "paint", collide=False)
    t = 0.07
    for (x0, x1, y0, y1) in ((-W, W, H - t, H), (-W, W, -H, -H + t), (-W, -W + t, -H + t, H - t), (W - t, W, -H + t, H - t)):
        box("Border", x0, x1, y0, y1, -D - 0.065, -D - 0.04, "gilt", collide=False)
    for (i, (x, y)) in enumerate(((-W + 0.035, H - 0.035), (W - 0.035, H - 0.035), (-W + 0.035, -H + 0.035), (W - 0.035, -H + 0.035))):
        if i == 3:
            tube("BoltHole", (x, y, -D - 0.066), (x, y, -D - 0.062), 0.02, "dark", 10)
            box("Verdigris", x - 0.03, x + 0.03, -H - 0.17, y - 0.02, -D - 0.006, -D - 0.002, "verdigris", collide=False)
            continue
        tube("Rosette", (x, y, -D - 0.065), (x, y, -D - 0.08), 0.045, "gilt", 12)
        ball("RosetteNut", (x, y, -D - 0.08), 0.022, "steel_dk", 4, 8)
    for s in (-1, 1):  # laurel sprigs on the backer beside the plate
        x = s * (W + 0.09)
        tube("LaurelStem", (x, -0.48, -D - 0.008), (x, 0.48, -D - 0.008), 0.01, "gilt", 6)
        for k in range(6):
            y = -0.4 + k * 0.16
            for q in (-1, 1):
                obox("LaurelLeaf", (x + q * 0.035, y, -D - 0.01), (0.03, 0.05, 0.006), "gilt", roll=q * 35.0)
    for x in (-1.6, 0.7):
        box("Tarnish", x - 0.2, x + 0.2, -H + t, -H + t + 0.05, -D - 0.043, -D - 0.04, "verdigris", collide=False)
    # picture light: a hooded tube on two arms over the plate
    for x in (-1.6, 1.6):
        box("ArmFoot", x - 0.05, x + 0.05, H + 0.05, H + 0.15, -D - 0.02, -D, "gilt", collide=False)
        tube("Arm", (x, H + 0.1, -D - 0.02), (x, H + 0.36, -0.5), 0.016, "gilt", 8)
    tube("Hood", (-2.0, H + 0.36, -0.5), (2.0, H + 0.36, -0.5), 0.06, "gilt", 12)
    box("HoodGlass", -1.95, 1.95, H + 0.293, H + 0.303, -0.53, -0.47, "bulb", collide=False)
    for x in (-1.3, 0.0, 1.3):
        sign_lamp((x, H + 0.29, -0.5), (x, 0.0, -D))
    face((0.0, 0.0, -D - 0.042), *FRONT, 2 * (W - t) - 0.14, 2 * (H - t) - 0.08)


def marquee():
    """Theater: a wedge canopy out over the door, a white letter board on its front in a bulb
    frame (some dead), letter rails, chains back to the wall, a neon line along the top."""
    W, H = 3.0, 0.5
    ZF = -1.25  # the board's front
    hull("Canopy", [(s * (W + 0.1 - 0.5 * k), y, z) for s in (-1, 1) for (k, y, z) in ((0, -H - 0.1, 0.0), (0, H + 0.1, 0.0), (1, -H - 0.1, ZF + 0.06), (1, H + 0.1, ZF + 0.06))], "steel_dk", collide=False)
    WB = W - 0.5
    box("BoardFrame", -WB - 0.1, WB + 0.1, -H - 0.1, H + 0.1, ZF, ZF + 0.06, "sg_maroon", collide=False)
    box("PaintBoard", -WB, WB, -H, H, ZF - 0.02, ZF, "paint", collide=False)
    for y in (-0.33, 0.0, 0.33):
        box("LetterRail", -WB, WB, y - 0.012, y + 0.012, ZF - 0.035, ZF - 0.02, "steel", collide=False)
    n = 15
    for i in range(n):
        x = -WB - 0.05 + (2 * WB + 0.1) * i / (n - 1)
        for (y, off) in ((H + 0.05, 0), (-H - 0.05, 1)):
            deadb = (i * 7 + off * 3) % 6 == 0
            ball("Bulb", (x, y, ZF - 0.03), 0.045, "dark" if deadb else "bulb", 4, 10)
    for y in (-0.25, 0.25):
        for s in (-1, 1):
            ball("Bulb", (s * (WB + 0.05), y, ZF - 0.03), 0.045, "bulb", 4, 10)
    # underside: four downlights (they light the pavement at the door)
    for (x, dead) in ((-1.8, False), (-0.6, True), (0.6, False), (1.8, False)):
        tube("Downlight", (x, -H - 0.1, -0.6), (x, -H - 0.13, -0.6), 0.09, "dark" if dead else "bulb", 12)
        if not dead:
            sign_lamp((x, -H - 0.14, -0.6), (x, -H - 3.0, -0.8))
    for s in (-1, 1):
        x = s * (WB - 0.2)
        tube("Chain", (x, H + 0.1, ZF + 0.25), (x, H + 0.95, -0.02), 0.014, "steel", 6)
        box("ChainPlate", x - 0.07, x + 0.07, H + 0.88, H + 1.02, -0.03, 0.0, "steel_dk", collide=False)
    tube("Neon", (-WB, H + 0.14, ZF + 0.02), (WB - 0.9, H + 0.14, ZF + 0.02), 0.022, "neon_pink", 8)
    tube("NeonDead", (WB - 0.8, H + 0.14, ZF + 0.02), (WB, H + 0.14, ZF + 0.02), 0.022, "dark", 8)
    for x in (-WB + 0.3, 0.0, WB - 0.3):
        box("NeonClip", x - 0.015, x + 0.015, H + 0.1, H + 0.165, ZF + 0.0, ZF + 0.04, "sg_chrome", collide=False)
    for x in (-1.1, 0.9):
        box("RustRun", x - 0.03, x + 0.03, -H, -H + 0.14, ZF - 0.025, ZF - 0.01, "rust", collide=False)
    # the bulb frame lights the board itself
    for x in (-1.6, 0.0, 1.6):
        sign_lamp((x, H + 0.05, ZF - 0.09), (x, 0.0, ZF), omni=2.2)
    face((0.0, 0.0, ZF - 0.037), *FRONT, 2 * WB - 0.2, 2 * H - 0.1)


def arch():
    """Casino: a painted name band under a gilded arch of voussoirs ringed with bulbs, a star on
    the keystone, turned posts with ball finials at the ends; one finial gone, gilt flaking."""
    W, H, D = 2.8, 0.45, 0.2
    box("PaintBand", -W, W, -H, H, -D, 0.0, "paint", collide=False)
    for (y0, y1) in ((H, H + 0.08), (-H - 0.08, -H)):
        box("BandTrim", -W - 0.05, W + 0.05, y0, y1, -D - 0.05, 0.0, "gilt", collide=False)
    R = 2.35  # arch half-width, springing from the band's top
    E = 0.42  # its rise, as a share of R
    cy = H + 0.08
    N = 13
    for i in range(N):
        a = math.pi * (i + 0.5) / N
        cx, yy = R * math.cos(a), cy + (R * E) * math.sin(a)
        tang = math.degrees(math.atan2(E * math.cos(a), -math.sin(a)))
        flaked = i in (3, 9)
        hd = D * 0.5 + 0.015 * (i % 2)  # alternate stones stand proud, so neighbors never share a face
        obox("Voussoir", (cx, yy, -hd), (R * math.pi / N * 0.5, 0.11, hd), "stone_dk" if flaked else "gilt", roll=tang)
        if i % 2 == 0:
            ball("Bulb", (cx, yy, -D - 0.035), 0.05, "dark" if i == 4 else "bulb", 4, 10)
    hull("Tympan", [(x, y, z) for (x, y) in ((-R + 0.25, cy), (R - 0.25, cy), (-R * 0.6, cy + R * 0.3), (R * 0.6, cy + R * 0.3), (0.0, cy + R * 0.37)) for z in (-D + 0.07, 0.0)], "sg_maroon", collide=False)
    # keystone star
    sy = cy + R * E + 0.12
    pts = []
    for k in range(10):
        a = math.pi / 2 + k * math.pi / 5
        rr = 0.26 if k % 2 == 0 else 0.11
        pts.append((rr * math.cos(a), sy + rr * math.sin(a)))
    for k in range(0, 10, 2):
        (ax, ay), (bx, by), (cx2, cy2) = pts[k], pts[(k + 1) % 10], pts[(k - 1) % 10]
        hull("Star", [(px, py, z) for (px, py) in ((ax, ay), (bx, by), (cx2, cy2)) for z in (-D - 0.06, -D)] + [(0.0, sy, -D - 0.09), (0.0, sy, -D)], "gilt", collide=False)
    for (s, there) in ((-1, True), (1, False)):
        x = s * (W + 0.18)
        tube("Post", (x, -H - 0.35, -D * 0.5), (x, H + 0.5, -D * 0.5), 0.085, "gilt", 14)
        for y in (-H - 0.3, H + 0.42):
            tube("PostRing", (x, y, -D * 0.5), (x, y + 0.06, -D * 0.5), 0.11, "sg_maroon", 14)
        box("PostTie", min(x, s * W), max(x, s * W), -0.05, 0.05, -D * 0.5 - 0.03, -D * 0.5 + 0.03, "gilt", collide=False)
        if there:
            ball("Finial", (x, H + 0.6, -D * 0.5), 0.13, "gilt", 6, 12)
        else:
            tube("FinialPin", (x, H + 0.5, -D * 0.5), (x, H + 0.58, -D * 0.5), 0.02, "rust", 6)
    for x in (-1.4, 0.3, 1.9):
        box("Flake", x - 0.12, x + 0.12, H + 0.01, H + 0.07, -D - 0.054, -D - 0.05, "stone_dk", collide=False)
    for (x, dead) in ((-1.6, False), (0.0, False), (1.6, True)):
        uplight(x, -H - 0.36, (x, 0.0, -D), dead)
    face((0.0, 0.0, -D - 0.002), *FRONT, 2 * W - 0.3, 2 * H - 0.12)


def channel():
    """Office tower: a dark backing screen between two steel rails on stand-off brackets (one
    bent), a wiring raceway under it with a hanging cable, rust runs from the bolts."""
    W, H, D = 3.2, 0.5, 0.26
    box("PaintScreen", -W + 0.1, W - 0.1, -H + 0.08, H - 0.08, -D - 0.015, -D + 0.015, "paint", collide=False)
    for y in (H, -H):
        box("Rail", -W, W, y - 0.08, y + 0.08, -D - 0.06, -D + 0.06, "steel", collide=False)
    for (i, x) in enumerate((-2.7, -0.9, 0.9, 2.7)):
        for y in (H, -H):
            bent = i == 3 and y < 0
            tube("StandOff", (x, y, 0.0), (x + (0.12 if bent else 0.0), y - (0.1 if bent else 0.0), -D + 0.06), 0.03, "steel_dk", 8)
            tube("WallFlange", (x, y, 0.0), (x, y, -0.02), 0.07, "steel_dk", 10)
            box("RustRun", x - 0.025, x + 0.025, y - 0.45, y - 0.07, -0.006, -0.002, "rust", collide=False)
    for x in (-W + 0.1, W - 0.1):
        box("EndPost", x - 0.04, x + 0.04, -H, H, -D - 0.05, -D + 0.05, "steel_dk", collide=False)
    for k in range(9):  # perforation rows read as slots
        x = -2.6 + k * 0.65
        box("Slot", x - 0.2, x + 0.2, H - 0.2, H - 0.17, -D - 0.019, -D - 0.015, "dark", collide=False)
        box("Slot", x - 0.2, x + 0.2, -H + 0.17, -H + 0.2, -D - 0.019, -D - 0.015, "dark", collide=False)
    box("Raceway", -W + 0.3, W - 0.3, -H - 0.2, -H - 0.08, -D - 0.05, -D + 0.07, "steel_dk", collide=False)
    tube("Cable", (W - 0.7, -H - 0.2, -D), (W - 0.62, -H - 0.75, -D + 0.05), 0.012, "black", 6)
    tube("Conduit", (-W + 0.5, -H - 0.14, -D + 0.07), (-W + 0.5, -H - 0.14, 0.0), 0.022, "steel", 8)
    rivets([(x, y) for x in (-2.2, -0.4, 1.4) for y in (H, -H)], -D - 0.06)
    box("TopCap", -W, W, H + 0.08, H + 0.12, -0.38, 0.0, "steel_dk", collide=False)
    for (x, dead) in ((-1.9, False), (0.0, False), (1.9, True)):
        gooseneck(x, H + 0.12, -D, dead, reach=1.2)
    face((0.0, 0.0, -D - 0.017), *FRONT, 2 * W - 0.6, 2 * H - 0.5)


def cast():
    """Housing slab: a board-formed concrete slab with chamfered ends, tie holes, a corner broken
    off to its rebar, water stains, two caged bulkhead lamps on its top edge."""
    W, H, D = 3.1, 0.6, 0.24
    hull("Slab", [(x, y, z) for (x, y) in ((-W, -H + 0.15), (-W + 0.15, -H), (W - 0.15, -H), (W, -H + 0.15), (W, H - 0.15), (W - 0.15, H), (-W + 0.5, H), (-W, H - 0.45)) for z in (-D, 0.0)], "concrete", collide=False)
    box("PaintField", -W + 0.55, W - 0.3, -H + 0.16, H - 0.16, -D - 0.02, -D, "paint", collide=False)
    for k in range(7):  # board lines on the border, top and bottom
        x = -W + 0.6 + k * 0.82
        for (y0, y1) in ((H - 0.15, H - 0.01), (-H + 0.01, -H + 0.15)):
            box("BoardLine", x - 0.006, x + 0.006, y0, y1, -D - 0.006, -D - 0.001, "stone_dk", collide=False)
    for x in (-W + 0.42, W - 0.16):
        for y in (-0.3, 0.3):
            tube("TieHole", (x, y, -D - 0.004), (x, y, -D + 0.001), 0.03, "stone_dk", 10)
    # the broken top-left corner: rebar out of the break, a lump hanging on one bar
    for (i, (dy, dz)) in enumerate(((-0.02, -0.07), (-0.18, -0.16))):
        tube("Rebar", (-W + 0.3, H - 0.2 + dy, dz), (-W - 0.1 + 0.08 * i, H + 0.02 + dy, dz - 0.03), 0.014, "rust", 6)
    blob("Lump", (-W - 0.06, H - 0.02, -0.1), 0.09, "concrete", 11, squash=0.8)
    for x in (-1.5, 0.4, 2.2):
        box("Stain", x - 0.05, x + 0.05, -H + 0.01, -H + 0.15, -D - 0.004, -D - 0.001, "stone_dk", collide=False)
        box("StainRun", x - 0.03, x + 0.03, -H - 0.35, -H + 0.01, -0.005, -0.002, "stone_dk", collide=False)
    for i in range(5):
        obox("Moss", (W - 0.5 + i * 0.09, -H + 0.04, -D - 0.006), (0.05, 0.03, 0.006), "moss", roll=9.0 * (i - 2))
    for (x, dead) in ((-1.5, False), (0.2, False), (1.9, True)):
        box("LampBase", x - 0.16, x + 0.16, H, H + 0.04, -D - 0.3, -D + 0.14, "steel_dk", collide=False)
        ball("LampGlass", (x, H, -D - 0.16), 0.11, "dark" if dead else "bulb", 4, 12)
        for k in range(4):
            a = math.pi * k / 4
            for q in (-1, 1):
                tube("Cage", (x + q * 0.13 * math.cos(a), H, -D - 0.16 + q * 0.13 * math.sin(a)), (x, H - 0.145, -D - 0.16), 0.008, "steel_dk", 5)
        if not dead:
            sign_lamp((x, H - 0.06, -D - 0.16), (x, 0.0, -D), omni=2.6)
    face((0.125, 0.0, -D - 0.022), *FRONT, 2 * W - 1.05, 2 * H - 0.42)


def tile():
    """Stepped apartments: a mosaic band, two-color tiles round a painted field, a dozen fallen
    out to the mortar, a bronze frame, a hooded strip light over it."""
    W, H, D = 3.0, 0.6, 0.1
    box("Backer", -W, W, -H, H, -D, 0.0, "mortar", collide=False)
    T = 0.2
    nx, ny = int(round(2 * W / T)), int(round(2 * H / T))
    rnd = random.Random(5)
    for i in range(nx):
        for j in range(ny):
            if 1 <= j < ny - 1 and 2 <= i < nx - 2:
                continue  # the field
            if rnd.random() < 0.12:
                continue  # fallen out
            x, y = -W + (i + 0.5) * T, -H + (j + 0.5) * T
            box("Tile", x - T * 0.46, x + T * 0.46, y - T * 0.46, y + T * 0.46, -D - 0.018, -D, "tile_a" if (i + j) % 2 == 0 else "tile_b", collide=False)
    box("PaintField", -W + 2 * T, W - 2 * T, -H + T, H - T, -D - 0.022, -D, "paint", collide=False)
    for (x0, x1, y0, y1) in ((-W - 0.05, W + 0.05, H, H + 0.05), (-W - 0.05, W + 0.05, -H - 0.05, -H), (-W - 0.05, -W, -H, H), (W, W + 0.05, -H, H)):
        box("Frame", x0, x1, y0, y1, -D - 0.035, 0.0, "gilt", collide=False)
    for x in (-2.0, 0.6):
        box("Verdigris", x - 0.04, x + 0.04, -H - 0.3, -H - 0.05, -0.005, -0.002, "verdigris", collide=False)
    for x in (-2.2, 2.2):
        box("HoodArm", x - 0.03, x + 0.03, H + 0.05, H + 0.3, -0.03, 0.0, "steel_dk", collide=False)
        box("HoodArm", x - 0.03, x + 0.03, H + 0.27, H + 0.3, -0.5, -0.03, "steel_dk", collide=False)
    hull("Hood", [(x, y, z) for x in (-2.6, 2.6) for (y, z) in ((H + 0.3, -0.36), (H + 0.3, -0.64), (H + 0.4, -0.42), (H + 0.4, -0.58))], "steel_dk", collide=False)
    tube("StripTube", (-2.4, H + 0.275, -0.5), (0.8, H + 0.275, -0.5), 0.025, "bulb", 10)
    tube("StripTubeDead", (0.9, H + 0.275, -0.5), (2.4, H + 0.275, -0.5), 0.025, "dark", 10)
    for x in (-1.9, -0.8, 0.3):
        sign_lamp((x, H + 0.275, -0.5), (x, 0.0, -D))
    face((0.0, 0.0, -D - 0.024), *FRONT, 2 * W - 4 * T - 0.14, 2 * H - 2 * T - 0.06)


def letterboard():
    """High school: a notice case, an aluminium frame round a felt letter board, a crest on the
    header, hinges and a lock, a note taped on, one side of the frame pried open."""
    W, H, D = 2.7, 0.6, 0.16
    box("Case", -W, W, -H, H, -D, 0.0, "steel_dk", collide=False)
    box("PaintFelt", -W + 0.12, W - 0.12, -H + 0.12, H - 0.3, -D - 0.012, -D, "paint", collide=False)
    for y in (-0.42, 0.24):  # the letter grooves, clear of the text
        box("Groove", -W + 0.12, W - 0.12, y - 0.006, y + 0.006, -D - 0.015, -D - 0.012, "dark", collide=False)
    t = 0.1
    for (x0, x1, y0, y1) in ((-W, W, H - t, H), (-W, W, -H, -H + t), (-W, -W + t, -H + t, H - t)):
        box("Frame", x0, x1, y0, y1, -D - 0.05, -D, "steel", collide=False)
    obox("FramePried", (W - t * 0.5, 0.0, -D - 0.055), (t * 0.5, H - t, 0.025), "steel", yaw=-9.0, pivot=(W, 0.0, -D - 0.03))
    box("Header", -W + t, W - t, H - 0.28, H - t, -D - 0.03, -D, "enamel_w", collide=False)
    hull("Crest", [(x, y, z) for (x, y) in ((-0.13, H - 0.12), (0.13, H - 0.12), (0.13, H - 0.2), (0.0, H - 0.27), (-0.13, H - 0.2)) for z in (-D - 0.05, -D - 0.03)], "sg_maroon", collide=False)
    for y in (-0.35, 0.3):
        tube("Hinge", (-W - 0.015, y - 0.08, -D - 0.03), (-W - 0.015, y + 0.08, -D - 0.03), 0.02, "steel", 8)
    tube("Lock", (W - 0.25, -H + 0.05, -D - 0.05), (W - 0.25, -H + 0.05, -D - 0.065), 0.025, "gilt", 10)
    obox("Note", (2.2, 0.33, -D - 0.033), (0.11, 0.075, 0.003), "sg_paper", roll=7.0)
    obox("Tape", (2.2, 0.4, -D - 0.037), (0.035, 0.012, 0.002), "white", roll=7.0)
    for x in (-1.7, 0.2):
        box("RustRun", x - 0.03, x + 0.03, -H - 0.3, -H, -0.005, -0.002, "rust", collide=False)
    hull("Hood", [(x, y, z) for x in (-W - 0.05, W + 0.05) for (y, z) in ((H, 0.0), (H, -0.45), (H + 0.12, 0.0), (H + 0.05, -0.45))], "steel", collide=False)
    tube("HoodTube", (-2.2, H - 0.03, -0.36), (2.2, H - 0.03, -0.36), 0.022, "bulb", 10)
    for x in (-2.2, 2.2):
        box("TubeClip", x - 0.02, x + 0.02, H - 0.055, H, -0.38, -0.34, "sg_chrome", collide=False)
    for x in (-1.5, 0.0, 1.5):
        sign_lamp((x, H - 0.03, -0.36), (x, -0.1, -D))
    face((0.0, -0.09, -D - 0.014), *FRONT, 2 * W - 0.4, 2 * H - 0.56)


def hatch():
    """Bunker club: a riveted blast plate with clipped corners, hazard chevrons on one end, a
    locking wheel on the other, a neon ring on stand-offs (one side dead), rust bleeding down."""
    W, H, D = 2.6, 0.7, 0.14
    c = 0.22
    outline = ((-W + c, -H), (W - c, -H), (W, -H + c), (W, H - c), (W - c, H), (-W + c, H), (-W, H - c), (-W, -H + c))
    hull("PaintPlate", [(x, y, z) for (x, y) in outline for z in (-D, 0.0)], "paint", collide=False)
    rv = [(-W + 0.12 + k * (2 * W - 0.24) / 11, y) for k in range(12) for y in (H - 0.09, -H + 0.09)]
    rv = [p for p in rv if abs(p[0]) < W - c]
    rv += [(s * (W - 0.09), y) for s in (-1, 1) for y in (-0.3, 0.0, 0.3)]
    rivets(rv, -D)
    for k in range(4):  # hazard chevrons, right end
        x = W - 0.4 - k * 0.11
        obox("Chevron", (x, 0.0, -D - 0.006), (0.04, 0.3, 0.005), "hazard_y" if k % 2 == 0 else "black", roll=-28.0)
    wx = -W + 0.5  # the locking wheel
    tube("WheelHub", (wx, 0.0, -D), (wx, 0.0, -D - 0.14), 0.05, "steel_dk", 12)
    N = 12
    for k in range(N):
        a0, a1 = 2 * math.pi * k / N, 2 * math.pi * (k + 1) / N
        tube("WheelRim", (wx + 0.27 * math.cos(a0), 0.27 * math.sin(a0), -D - 0.12), (wx + 0.27 * math.cos(a1), 0.27 * math.sin(a1), -D - 0.12), 0.025, "steel", 8)
        ball("WheelJoint", (wx + 0.27 * math.cos(a0), 0.27 * math.sin(a0), -D - 0.12), 0.025, "steel", 4, 8)
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.4
        tube("WheelSpoke", (wx, 0.0, -D - 0.12), (wx + 0.27 * math.cos(a), 0.27 * math.sin(a), -D - 0.12), 0.018, "steel", 6)
    ring = [(-W + 0.95, H - 0.2), (W - 0.95, H - 0.2), (W - 0.95, -H + 0.2), (-W + 0.95, -H + 0.2)]
    for i in range(4):
        (ax, ay), (bx, by) = ring[i], ring[(i + 1) % 4]
        tube("Neon" if i != 1 else "NeonDead", (ax, ay, -D - 0.06), (bx, by, -D - 0.06), 0.022, "neon_pink" if i != 1 else "dark", 8)
        ball("NeonBend", (ax, ay, -D - 0.06), 0.022, "neon_pink" if i not in (1, 2) else "dark", 4, 8)
        tube("NeonPost", (ax, ay, -D), (ax, ay, -D - 0.06), 0.012, "sg_chrome", 6)
    for x in (-1.4, 0.2, 1.3):
        box("RustRun", x - 0.035, x + 0.035, -H - 0.4, -H + 0.0, -0.006, -0.002, "rust", collide=False)
        box("RustBloom", x - 0.09, x + 0.09, -H + 0.02, -H + 0.07, -D - 0.004, -D - 0.001, "rust", collide=False)
    for (x, y) in ((-0.6, H - 0.2), (0.6, -H + 0.2)):
        sign_lamp((x, y, -D - 0.06), (x, 0.0, -D), "pink", 2.2)
    face((0.0, 0.0, -D - 0.002), *FRONT, 2 * W - 2.2, 2 * H - 0.62)


def banner():
    """Museum: a cloth banner laced between two poles out from the wall, its lower corner torn and
    hanging, a small pennant beside it, two spots on arms above."""
    W, H = 2.7, 0.62
    Z = -0.5
    for y in (H + 0.08, -H - 0.08):
        tube("Pole", (-W - 0.15, y, Z), (W + 0.15, y, Z), 0.03, "steel", 10)
        for s in (-1, 1):
            x = s * (W + 0.1)
            tube("PoleArm", (x, y, 0.0), (x, y, Z), 0.025, "steel_dk", 8)
            tube("ArmFlange", (x, y, 0.0), (x, y, -0.02), 0.06, "steel_dk", 10)
            ball("PoleEnd", (s * (W + 0.15), y, Z), 0.045, "gilt", 4, 10)
    hull("PaintCloth", [(x, y, z) for (x, y) in ((-W, H), (W, H), (W, -H), (-W + 0.7, -H), (-W, -H + 0.5)) for z in (Z - 0.008, Z + 0.008)], "paint", collide=False)
    hull("TornFlap", [(-W, -H + 0.5, Z), (-W + 0.7, -H, Z), (-W + 0.25, -H - 0.3, Z + 0.12), (-W, -H + 0.5, Z + 0.012), (-W + 0.7, -H, Z + 0.012), (-W + 0.25, -H - 0.3, Z + 0.132)], "fabric", collide=False)
    for k in range(10):  # lacing to the poles, top and (where the cloth still is) bottom
        x = -W + 0.15 + k * (2 * W - 0.3) / 9
        tube("Lace", (x, H - 0.03, Z - 0.012), (x, H + 0.08, Z - 0.03), 0.008, "fabric", 5)
        if x > -W + 0.8:
            tube("Lace", (x, -H + 0.03, Z - 0.012), (x, -H - 0.08, Z - 0.03), 0.008, "fabric", 5)
        tube("Grommet", (x, H - 0.05, Z - 0.008), (x, H - 0.05, Z - 0.014), 0.02, "gilt", 8)
    for x in (-1.3, 0.9):
        box("Stain", x - 0.12, x + 0.12, -H + 0.02, -H + 0.3, Z - 0.012, Z - 0.008, "dirt", collide=False)
    hull("Pennant", [(x, y, z) for (x, y) in ((W + 0.32, H + 0.05), (W + 0.72, H + 0.05), (W + 0.52, -0.25)) for z in (Z - 0.006, Z + 0.006)], "sg_maroon", collide=False)
    tube("PennantRod", (W + 0.15, H + 0.08, Z), (W + 0.76, H + 0.08, Z), 0.015, "steel", 6)
    box("TopCap", -1.9, 1.9, H + 0.34, H + 0.38, -0.38, 0.0, "steel_dk", collide=False)
    for x in (-1.8, 1.8):
        box("CapBracket", x - 0.03, x + 0.03, H + 0.0, H + 0.34, -0.06, 0.0, "steel_dk", collide=False)
    for (x, dead) in ((-1.4, False), (1.4, False)):
        gooseneck(x, H + 0.38, Z, dead, reach=1.35)
    face((0.15, 0.03, Z - 0.01), *FRONT, 2 * W - 1.0, 2 * H - 0.3)


def fin():
    """Mall: a painted light box out over a row of slanted aluminium fins on two rails, one fin
    slipped and hanging, a cyan neon underline."""
    W, H, D = 3.0, 0.5, 0.3
    for y in (0.62, -0.62):
        box("Rail", -W - 0.1, W + 0.1, y - 0.04, y + 0.04, -0.08, -0.02, "steel_dk", collide=False)
        for x in (-2.6, 0.0, 2.6):
            tube("RailFix", (x, y, 0.0), (x, y, -0.02), 0.05, "steel_dk", 10)
    n = 17
    for i in range(n):
        x = -W + i * (2 * W) / (n - 1)
        if i == 13:
            obox("FinFallen", (x + 0.1, -0.5, -0.2), (0.02, 0.62, 0.11), "sg_chrome", yaw=25.0, roll=18.0, pivot=(x, 0.62, -0.08))
            continue
        obox("Fin", (x, 0.0, -0.19), (0.02, 0.78, 0.11), "sg_chrome", yaw=25.0)
    ZB = -D - 0.04  # the box's back
    box("PaintBox", -W + 0.5, W - 0.5, -H, H, ZB - 0.14, ZB, "paint", collide=False)
    for s in (-1, 1):
        x = s * (W - 0.5)
        box("BoxEnd", min(x, x + s * 0.06), max(x, x + s * 0.06), -H - 0.03, H + 0.03, ZB - 0.155, ZB + 0.01, "steel_dk", collide=False)
        for y in (0.3, -0.3):
            tube("BoxStay", (s * 2.0, y, -0.08), (s * 2.0, y, ZB), 0.02, "steel", 8)
    ZN = ZB - 0.34  # the neon lines stand 0.2 m in front of the face
    tube("Neon", (-W + 0.6, -H - 0.12, ZN), (W - 1.4, -H - 0.12, ZN), 0.022, "neon_cyan", 8)
    tube("Neon", (-W + 0.6, H + 0.12, ZN), (W - 0.6, H + 0.12, ZN), 0.022, "neon_cyan", 8)
    tube("NeonDead", (W - 1.3, -H - 0.12, ZN), (W - 0.6, -H - 0.12, ZN), 0.022, "dark", 8)
    for x in (-W + 0.7, 0.0, W - 0.7):
        for y in (-H - 0.12, H + 0.12):
            tube("NeonHanger", (x, y, ZN), (x, y * 0.9, ZB - 0.1), 0.01, "sg_chrome", 5)
    for x in (-1.5, 1.2):
        box("Streak", x - 0.03, x + 0.03, -H + 0.02, -H + 0.4, ZB - 0.144, ZB - 0.14, "dirt", collide=False)
    for (x, y) in ((-1.2, -H - 0.12), (0.2, -H - 0.12), (-1.6, H + 0.12), (0.0, H + 0.12), (1.6, H + 0.12)):
        sign_lamp((x, y, ZN), (x, 0.0, ZB - 0.14), "cyan", 2.0)
    face((0.0, 0.0, ZB - 0.142), *FRONT, 2 * W - 1.4, 2 * H - 0.16)


def scoreboard():
    """Sports hall: a scoreboard cabinet in a yellow frame, bulb rows top and bottom (gaps where
    they blew), a horn on top, a shot clock hanging off one end by its cable."""
    W, H, D = 2.8, 0.62, 0.3
    box("Cabinet", -W, W, -H, H, -D, 0.0, "black", collide=False)
    box("PaintPanel", -W + 0.3, W - 0.3, -H + 0.2, H - 0.2, -D - 0.02, -D, "paint", collide=False)
    t = 0.08
    for (x0, x1, y0, y1) in ((-W - t, W + t, H, H + t), (-W - t, W + t, -H - t, -H), (-W - t, -W, -H, H), (W, W + t, -H, H)):
        box("Frame", x0, x1, y0, y1, -D - 0.04, 0.0, "hazard_y", collide=False)
    n = 19
    for i in range(n):
        x = -W + 0.2 + i * (2 * W - 0.4) / (n - 1)
        for (y, off) in ((H - 0.1, 0), (-H + 0.1, 2)):
            if (i * 5 + off) % 7 == 0:
                tube("Socket", (x, y, -D), (x, y, -D - 0.012), 0.03, "steel_dk", 8)
                continue
            ball("Bulb", (x, y, -D - 0.015), 0.04, "bulb", 4, 10)
    for s in (-1, 1):  # vents on the ends of the face
        for k in range(4):
            box("Vent", s * (W - 0.15) - 0.07, s * (W - 0.15) + 0.07, -0.18 + k * 0.1, -0.15 + k * 0.1, -D - 0.008, -D, "steel_dk", collide=False)
    box("HornFoot", -0.12, 0.12, H + t, H + t + 0.05, -D + 0.02, -D + 0.2, "steel_dk", collide=False)
    hull("Horn", [(r * math.cos(a), H + t + 0.17 + r * math.sin(a), z) for (r, z) in ((0.05, -D + 0.2), (0.13, -D - 0.08)) for a in [2 * math.pi * k / 12 for k in range(12)]], "steel", collide=False)
    # shot clock hanging off the right end
    tube("ClockCable", (W + t - 0.03, -H - t, -D * 0.5), (W + 0.02, -H - 0.45, -D * 0.5), 0.012, "black", 6)
    obox("ShotClock", (W + 0.02, -H - 0.6, -D * 0.5), (0.2, 0.18, 0.12), "black", roll=11.0)
    obox("ShotFace", (W + 0.02, -H - 0.6, -D * 0.5 - 0.122), (0.15, 0.13, 0.004), "steel_dk", roll=11.0)
    for x in (-1.6, 0.5):
        box("RustRun", x - 0.03, x + 0.03, -H - t - 0.3, -H - t, -0.006, -0.002, "rust", collide=False)
    for x in (-1.8, 0.0, 1.8):
        sign_lamp((x, H - 0.1, -D - 0.06), (x, 0.0, -D), omni=2.2)
    face((0.0, 0.0, -D - 0.022), *FRONT, 2 * W - 0.8, 2 * H - 0.5)


def enamel():
    """Parking garage: an enamel road board with clipped corners and a white border, a "P" disc
    on its left end, an arrow on the right, bolts, chips rusting through."""
    W, H, D = 2.7, 0.55, 0.06
    c = 0.14
    outline = ((-W + c, -H), (W - c, -H), (W, -H + c), (W, H - c), (W - c, H), (-W + c, H), (-W, H - c), (-W, -H + c))
    for y in (0.3, -0.3):
        box("BackRail", -W + 0.2, W - 0.2, y - 0.04, y + 0.04, -0.03, 0.0, "steel_dk", collide=False)
    hull("PaintBoard", [(x, y, z) for (x, y) in outline for z in (-D, -0.03)], "paint", collide=False)
    b = 0.05
    for (x0, x1, y0, y1) in ((-W + c, W - c, H - 0.04 - b, H - 0.04), (-W + c, W - c, -H + 0.04, -H + 0.04 + b), (-W + 0.04, -W + 0.04 + b, -H + c, H - c), (W - 0.04 - b, W - 0.04, -H + c, H - c)):
        box("Border", x0, x1, y0, y1, -D - 0.006, -D, "enamel_w", collide=False)
    px = -W + 0.62
    tube("PDisc", (px, 0.0, -D), (px, 0.0, -D - 0.02), 0.36, "enamel_w", 24)
    tube("PDiscIn", (px, 0.0, -D - 0.02), (px, 0.0, -D - 0.028), 0.31, "px_blue", 24)
    box("PStem", px + 0.05, px + 0.11, -0.2, 0.2, -D - 0.034, -D - 0.028, "enamel_w", collide=False)
    for (y0, y1) in ((0.14, 0.2), (-0.02, 0.04)):
        box("PBar", px - 0.07, px + 0.05, y0, y1, -D - 0.034, -D - 0.028, "enamel_w", collide=False)
    box("PBowl", px - 0.13, px - 0.07, -0.02, 0.2, -D - 0.034, -D - 0.028, "enamel_w", collide=False)
    ax = W - 0.6  # the arrow
    box("ArrowShaft", ax - 0.3, ax, -0.05, 0.05, -D - 0.008, -D, "enamel_w", collide=False)
    hull("ArrowHead", [(x, y, z) for (x, y) in ((ax, 0.17), (ax, -0.17), (ax + 0.22, 0.0)) for z in (-D - 0.008, -D)], "enamel_w", collide=False)
    rivets([(s * (W - 0.12), y) for s in (-1, 1) for y in (0.3, -0.3)], -D - 0.001, 0.028, "steel_dk")
    for (x, y, r) in ((-0.9, -0.42, 0.07), (1.1, 0.4, 0.06), (0.3, -0.44, 0.05)):
        tube("Chip", (x, y, -D - 0.004), (x, y, -D + 0.001), r, "rust", 9)
    for x in (-0.9, 0.3):
        box("RustRun", x - 0.02, x + 0.02, -H - 0.25, -H, -0.005, -0.002, "rust", collide=False)
    box("TopCap", -2.0, 2.0, H + 0.02, H + 0.06, -0.38, 0.0, "steel_dk", collide=False)
    for (x, dead) in ((-1.2, False), (1.2, False)):
        gooseneck(x, H + 0.06, -D, dead, reach=1.2)
    face((0.15, 0.0, -D - 0.002), *FRONT, 2 * W - 2.6, 2 * H - 0.3)


def pixel():
    """Tilt arcade: a painted field in a frame of colored blocks stepping in and out like pixels,
    a block heart at each end, a few blocks knocked out, a cyan neon zigzag under it."""
    W, H, D = 2.6, 0.5, 0.18
    box("PaintField", -W, W, -H, H, -D, 0.0, "paint", collide=False)
    P = 0.2
    keys = ("px_pink", "px_yellow", "px_blue")
    nx = int(round(2 * W / P)) + 2
    k = 0
    for i in range(nx):
        x = -W - P * 0.5 + i * P
        for (y, s) in ((H + P * 0.5, 1), (-H - P * 0.5, -1)):
            k += 1
            if k % 11 == 0:
                continue  # knocked out
            step = 0.04 if (i + (0 if s > 0 else 1)) % 2 == 0 else 0.0
            box("Px", x - P * 0.47, x + P * 0.47, y - P * 0.47 + s * step, y + P * 0.47 + s * step, -D - 0.04 - step, 0.0, keys[k % 3], collide=False)
    for j in range(int(round(2 * H / P))):
        y = -H + P * 0.5 + j * P
        for s in (-1, 1):
            k += 1
            x = s * (W + P * 0.5)
            box("Px", x - P * 0.47, x + P * 0.47, y - P * 0.47, y + P * 0.47, -D - (0.08 if j % 2 else 0.04), 0.0, keys[k % 3], collide=False)
    heart = ("01010", "11111", "11111", "01110", "00100")
    hp = 0.11
    for s in (-1, 1):
        for (r, row) in enumerate(heart):
            for (cidx, ch) in enumerate(row):
                if ch == "1" and not (s > 0 and r == 4):
                    x = s * (W - 0.42) + (cidx - 2) * hp
                    y = 0.22 - r * hp
                    box("Heart", x - hp * 0.46, x + hp * 0.46, y - hp * 0.46, y + hp * 0.46, -D - 0.03, -D, "sg_red", collide=False)
    # Neon zigzags over and under the frame, standing out in front of it so they light the face.
    ZN = -D - 0.22
    for sy in (-1, 1):
        zz = [(-W + 0.3 + i * 0.35, sy * (H + P + 0.12 + (0.1 if i % 2 else 0.0))) for i in range(15)]
        dead = (9, 10) if sy < 0 else ()
        for i in range(len(zz) - 1):
            deadz = i in dead
            tube("NeonDead" if deadz else "Neon", (zz[i][0], zz[i][1], ZN), (zz[i + 1][0], zz[i + 1][1], ZN), 0.02, "dark" if deadz else "neon_cyan", 8)
            ball("NeonBend", (zz[i][0], zz[i][1], ZN), 0.02, "dark" if i in dead[1:] else "neon_cyan", 4, 8)
        ball("NeonBend", (zz[-1][0], zz[-1][1], ZN), 0.02, "neon_cyan", 4, 8)
        for i in (0, 4, 8, 14):
            tube("NeonPost", (zz[i][0], zz[i][1], 0.0), (zz[i][0], zz[i][1], ZN), 0.01, "sg_chrome", 5)
        for i in ((2, 6, 12) if sy < 0 else (4, 10)):
            sign_lamp((zz[i][0], zz[i][1], ZN), (zz[i][0], 0.0, -D), "cyan", 2.2)
    for x in (-1.2, 0.9):
        box("Streak", x - 0.03, x + 0.03, -H + 0.02, -H + 0.35, -D - 0.004, -D - 0.001, "dirt", collide=False)
    face((0.0, 0.0, -D - 0.002), *FRONT, 2 * W - 1.9, 2 * H - 0.12)


FACADE = {"frieze": frieze, "pediment": pediment, "brass": brass, "marquee": marquee, "arch": arch,
          "channel": channel, "cast": cast, "tile": tile, "letterboard": letterboard, "hatch": hatch,
          "banner": banner, "fin": fin, "scoreboard": scoreboard, "enamel": enamel, "pixel": pixel}
