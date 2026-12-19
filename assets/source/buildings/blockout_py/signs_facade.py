# Facade sign carriers (2026-12-10-small-map-redesign.md, Q2): one sign shape per building on the
# large map, so the library's stone panel (wall) stops repeating. signs.py execs this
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


FACADE = {"brass": brass, "marquee": marquee, "fin": fin, "enamel": enamel}
