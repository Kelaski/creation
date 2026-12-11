# THE RIALTO, detail pass. Run from cinema.py after the collision pieces exist
# (start(..., detail=True)): this file paints the visible shells and adds visual detail and the
# solid clutter (the torn screen, the fallen roof, the box office's poster cases). Godot world
# coordinates (lib.py). Names used from cinema.py: T, X1, Z1, LZ, ROOF, TOP, MARQ, MARQ_Y,
# MARQ_TOP, the openings and WIN_* tables.
CITY.update({"carpet_purple": ("plaster", 2.0, (0.42, 0.24, 0.58)), "plaster_rose": ("plaster", 0.5, (1.0, 0.84, 0.80)),
             "stucco": ("plaster", 0.5, (0.80, 0.84, 0.88)), "marble": ("marble", 0.5, (1.0, 0.98, 0.94)), "panel_white": ("metal", 0.3, (0.96, 0.95, 0.90)),
             "panel_dark": ("metal", 0.3, (0.20, 0.19, 0.28)), "velvet": ("plaster", 2.0, (0.60, 0.16, 0.44)), "tile_black": ("tile", 1.0, (0.24, 0.22, 0.32)),
             "carpet_rust": ("fabric", 0.6, (0.62, 0.34, 0.26))})
COLORS.update(roles({"cn_red": "red", "cn_red_dk": "red_dk", "cn_gold": "brass", "cn_chrome": "chrome", "cn_dark": "trim_charcoal",
                     "cn_white": "trim_white", "cn_cloth": "trim_white", "cn_can": "chrome"}))
AZ = LZ + T  # the auditorium's front wall, inside face


# ---------------------------------------------------------------- shells: cut, then paint
def _indoors(p):
    return T < p.x < X1 - T and T < p.z < Z1 - T and p.y < ROOF


def _rule(shell, base, c, n):
    if n.y < -0.9 and c.y < 0.01:
        return None
    if base == "RoofMarquee":
        if n.y < -0.9:
            return "city_panel_white"
        return "city_panel_dark" if n.y > 0.3 else "city_panel_white"
    if shell in ("wall", "inner"):
        if n.y > 0.9:
            return "city_concrete"
        if shell == "wall" and not _indoors(c + n * 0.05):
            return "city_tile_black" if c.y < 1.0 else "city_stucco"
        if c.z + n.z * 0.05 < LZ + 0.15:   # the lobby, the booth over it
            if c.y > 4.0:
                return "city_plaster"
            return "city_marble" if c.y < 1.0 else "city_plaster_rose"
        return "city_velvet" if c.y < 4.0 else "city_plaster_rose"
    if shell == "floor":
        if n.y > 0.9:
            return "city_wood"
        return "city_plaster_cream" if n.y < -0.9 else "city_concrete"
    if shell == "roof":
        if n.y > 0.9:
            return "city_roof_tar"
        return "city_plaster_rose" if n.y < -0.9 else "city_concrete"
    return "city_concrete"


_walls = [o for o in shells() if o["shell"] in ("wall", "inner")]
cut_levels(_walls, (1.0, 4.0))
paint_shells(_rule)
settle_shells()
SPOTS = furniture_spots("cinema")

box("FloorPlate", T, X1 - T, 0.0, 0.015, T, LZ, "city_carpet_rust", collide=False)
box("FloorPlate", T, X1 - T, 0.0, 0.015, AZ, Z1 - T, "city_carpet_purple", collide=False)

# ---------------------------------------------------------------- facades
WF_F = WF("x", 0.0, -1)
WF_B = WF("x", Z1, 1)
WF_W = WF("z", 0.0, -1)
WF_E = WF("z", X1, 1)


def _grow(rects, m=0.14):
    return [(a - m, b + m, c - m, d + m) for (a, b, c, d) in rects]


def _slots(side):
    return [(c - WIN_W, c + WIN_W, 4 * f + 1.0, 4 * f + 2.4) for (s, f, c) in WIN_SLOTS if s == side]


for (W, a0, a1, holes) in ((WF_F, 0.0, X1, [DOOR_L, DOOR_R]), (WF_B, 0.0, X1, [SLIDE_HOLE]),
                           (WF_W, 0.0, Z1, [EXIT_W] + _slots("W")), (WF_E, 0.0, Z1, BLOWN_E + _slots("E"))):
    g = _grow(holes, 0.6 if W is WF_E else 0.14)
    band(W, a0, a1, 0.0, 0.3, 0.04, "city_concrete", g)
    band(W, a0, a1, 7.75, 8.0, 0.05, "city_stone", g)
    cornice(W, a0, a1, TOP, T, "city_stone", grow=0.05, ridge=True)
# The front: fluted pilasters at the corners and beside the marquee, red stripes over it, a
# stepped crown in the middle of the parapet line (below the top, never over it).
for a in (0.0, 1.9, 8.9, X1 - 0.4):
    WF_F.box("Pilaster", a, a + 0.4, 0.3, 7.75, 0.0, 0.07, "city_stone")
    for k in range(3):
        WF_F.box("Flute", a + 0.07 + 0.1 * k, a + 0.13 + 0.1 * k, 0.5, 7.5, 0.07, 0.085, "city_concrete")
for y in (5.75, 6.0, 7.45):
    WF_F.box("Stripe", 2.3, 8.9, y, y + 0.08, 0.0, 0.03, "cn_red")

# ---------------------------------------------------------------- the marquee
MX0, MX1, MZ0, MZ1 = MARQ
MF = WF("x", MZ0, -1)          # its front
MF.box("MarqueeTrim", MX0, MX1, MARQ_Y[0], MARQ_Y[0] + 0.07, 0.0, 0.03, "cn_red")
MF.box("MarqueeTrim", MX0, MX1, MARQ_Y[1] - 0.07, MARQ_Y[1], 0.0, 0.03, "cn_red")
for k in range(4):   # the letter rails, a few black letters left on them
    MF.box("LetterRail", MX0 + 0.15, MX1 - 0.15, MARQ_Y[0] + 0.16 + 0.13 * k, MARQ_Y[0] + 0.17 + 0.13 * k, 0.0, 0.012, "cn_dark")
r = rnd(8101)
for (row, xs) in ((2, (2.9, 3.2, 3.5, 4.1, 4.4, 5.3, 5.6, 5.9, 6.2)), (0, (3.4, 3.7, 4.6, 4.9, 5.2, 6.4, 7.1, 7.4))):
    for x in xs:
        y = MARQ_Y[0] + 0.18 + 0.13 * row
        MF.obox("MarqueeLetter", x, y + 0.11, 0.02, 0.085, 0.105, 0.008, "cn_dark", tilt=r.choice((0, 0, 0, 12, -18)))
for (W, a0, a1) in ((WF("z", MX0, -1), MZ0, MZ1), (WF("z", MX1, 1), MZ0, MZ1)):   # its ends
    W.box("MarqueeTrim", a0, a1 - 0.02, MARQ_Y[0], MARQ_Y[0] + 0.07, 0.0, 0.03, "cn_red")
# bulbs under the soffit (a third dead) and along the front's bottom edge
k = 0
for x in [MX0 + 0.3 + 0.5 * i for i in range(13)]:
    for z in (MZ0 + 0.3, MZ0 + 0.85):
        k += 1
        tube("BulbSocket", (x, MARQ_Y[0], z), (x, MARQ_Y[0] - 0.03, z), 0.045, "cn_chrome", 8)
        ball("MarqueeBulb", (x, MARQ_Y[0] - 0.06, z), 0.05, "bulb_dead" if k % 3 == 0 else "lit", 4, 8)
# two tie rods up to the wall, clear of the blade sign and under the board's blue line
for x in (3.9, 7.3):
    tube("MarqueeChain", (x, MARQ_Y[1] + 0.02, MZ0 + 0.1), (x, 6.05, -0.03), 0.018, "steel_dk", 5)
    tube("ChainEye", (x - 0.03, MARQ_Y[1] + 0.03, MZ0 + 0.1), (x + 0.03, MARQ_Y[1] + 0.03, MZ0 + 0.1), 0.04, "steel_dk", 8)
    WF_F.box("ChainPlate", x - 0.1, x + 0.1, 5.93, 6.17, 0.0, 0.045, "steel_dk")

# ---------------------------------------------------------------- box office, poster cases
# The box office: a round kiosk standing free under the marquee, between the two doors. Tiled
# drum, chrome counter, eight glazed bays on chrome posts (one smashed, the two at the back a
# door), a red drum cap with TICKETS on it, a low roof with a finial; the till still inside.
KX, KZ, KR = 5.6, -0.66, 0.52


def _kring(r, y, n=8, a0=22.5):
    return [(KX + r * math.sin(math.radians(a0 + 360.0 / n * i)), y, KZ - r * math.cos(math.radians(a0 + 360.0 / n * i))) for i in range(n)]


with clutter("BoxOffice", col=("hull", ("BoxOfficeBase", "BoxOfficeCap")), separate=True):
    tube("BoxOfficePlinth", (KX, 0.0, KZ), (KX, 0.07, KZ), 0.62, "city_concrete", 16)
    tube("BoxOfficeBase", (KX, 0.07, KZ), (KX, 1.0, KZ), 0.55, "city_tile_black", 16)
    for y in (0.28, 0.78):
        tube("BoxOfficeBand", (KX, y, KZ), (KX, y + 0.035, KZ), 0.562, "cn_chrome", 16)
    tube("BoxOfficeSill", (KX, 1.0, KZ), (KX, 1.06, KZ), 0.62, "cn_chrome", 16)
    tube("BoxOfficeHead", (KX, 2.1, KZ), (KX, 2.16, KZ), 0.57, "cn_chrome", 16)
    tube("BoxOfficeCap", (KX, 2.16, KZ), (KX, 2.44, KZ), 0.62, "cn_red", 16)
    for y in (2.19, 2.39):
        tube("BoxOfficeCapBand", (KX, y, KZ), (KX, y + 0.022, KZ), 0.632, "cn_chrome", 16)
    hull("BoxOfficeRoof", [(KX + 0.64 * math.cos(math.radians(22.5 * i)), 2.44, KZ + 0.64 * math.sin(math.radians(22.5 * i))) for i in range(16)]
         + [(KX + 0.2 * math.cos(math.radians(22.5 * i)), 2.56, KZ + 0.2 * math.sin(math.radians(22.5 * i))) for i in range(16)], "city_panel_dark", collide=False)
    tube("BoxOfficeFinial", (KX, 2.56, KZ), (KX, 2.66, KZ), 0.03, "cn_chrome", 8)
    ball("BoxOfficeFinial", (KX, 2.7, KZ), 0.06, "cn_chrome", 4, 8)
    _po, _pi = _kring(KR, 0.0), _kring(KR - 0.01, 0.0)
    for i in range(8):
        (x0, _, z0), (x1, _, z1) = _po[i], _po[(i + 1) % 8]
        (u0, _, w0), (u1, _, w1) = _pi[i], _pi[(i + 1) % 8]
        tube("BoxOfficePost", (x0, 1.06, z0), (x0, 2.1, z0), 0.022, "cn_chrome", 6)
        if i in (3, 4):      # the two bays at the back: the cashier's door
            hull("BoxOfficeDoor", [(x, y, z) for (x, z) in ((x0, z0), (x1, z1), (u0 * 0.98 + KX * 0.02, w0 * 0.98 + KZ * 0.02), (u1 * 0.98 + KX * 0.02, w1 * 0.98 + KZ * 0.02)) for y in (1.06, 2.1)], "cn_red_dk", collide=False)
            continue
        if i == 6:           # smashed: a fang of glass left in the frame's foot
            hull("BoxOfficeShard", [(x0, 1.06, z0), (u0, 1.06, w0), ((x0 + x1) / 2, 1.06, (z0 + z1) / 2), ((u0 + u1) / 2, 1.06, (w0 + w1) / 2),
                                    (x0 * 0.8 + x1 * 0.2, 1.42, z0 * 0.8 + z1 * 0.2), (u0 * 0.8 + u1 * 0.2, 1.42, w0 * 0.8 + w1 * 0.2)], "city_glass_dirty", collide=False)
            continue
        hull("BoxOfficeGlass", [(x, y, z) for (x, z) in ((x0, z0), (x1, z1), (u0, w0), (u1, w1)) for y in (1.06, 2.1)], "city_glass_dirty", collide=False)
        (mx, mz) = ((x0 + x1) / 2, (z0 + z1) / 2)
        tube("BoxOfficeRail", (x0, 1.5, z0), (x1, 1.5, z1), 0.012, "cn_chrome", 5)
    # the front bay (index 7 spans the street side): speaking grille, ticket tray
    _fz = KZ - KR * math.cos(math.radians(22.5))
    tube("BoxOfficeGrille", (KX, 1.72, _fz + 0.012), (KX, 1.72, _fz - 0.016), 0.075, "cn_chrome", 10)
    tube("BoxOfficeGrilleHole", (KX, 1.72, _fz + 0.016), (KX, 1.72, _fz - 0.02), 0.05, "cn_dark", 8)
    rbox("BoxOfficeTray", KX - 0.14, KX + 0.14, 1.06, 1.085, _fz - 0.11, _fz + 0.1, 0.01, "cn_dark")
    # inside, on the counter: the till, a ticket roll, the CLOSED card; a dead lamp under the cap
    rbox("BoxOfficeTill", KX - 0.3, KX - 0.02, 1.06, 1.24, KZ - 0.1, KZ + 0.16, 0.02, "cn_dark")
    box("BoxOfficeTillKeys", KX - 0.27, KX - 0.05, 1.24, 1.265, KZ - 0.07, KZ + 0.05, "cn_white", collide=False)
    box("BoxOfficeTillDrawer", KX - 0.28, KX - 0.04, 1.075, 1.13, KZ - 0.19, KZ - 0.1, "cn_chrome", collide=False)
    tube("BoxOfficeRoll", (KX + 0.12, 1.06, KZ - 0.05), (KX + 0.12, 1.1, KZ - 0.05), 0.07, "cn_red", 10)
    tube("BoxOfficeRollCore", (KX + 0.12, 1.1, KZ - 0.05), (KX + 0.12, 1.105, KZ - 0.05), 0.025, "cn_white", 8)
    obox("BoxOfficeCard", (KX + 0.2, 1.15, KZ - 0.3), (0.09, 0.09, 0.004), "cn_white", pitch=14, pivot=(KX + 0.2, 1.06, KZ - 0.3))
    tube("BoxOfficeStool", (KX + 0.05, 1.06, KZ + 0.24), (KX + 0.05, 1.3, KZ + 0.24), 0.02, "cn_chrome", 6)
    rbox("BoxOfficeSeatBack", KX - 0.11, KX + 0.21, 1.28, 1.62, KZ + 0.2, KZ + 0.27, 0.025, "cn_red_dk")
    tube("BoxOfficeLampStem", (KX, 2.1, KZ), (KX, 2.0, KZ), 0.015, "steel_dk", 6)
    ball("BoxOfficeLamp", (KX, 1.96, KZ), 0.05, "bulb_dead", 4, 8)
    # TICKETS across the cap's street side (read from the street: it starts at the high x)
    _tz = KZ - 0.66
    box("BoxOfficeBoard", KX - 0.33, KX + 0.33, 2.235, 2.365, _tz, KZ - 0.5, "cn_dark", collide=False)
    _ST = {"T": (((0, 1), (1, 1)), ((0.5, 1), (0.5, 0))), "I": (((0.5, 1), (0.5, 0)),), "C": (((1, 1), (0, 1), (0, 0), (1, 0)),),
           "K": (((0, 1), (0, 0)), ((1, 1), (0, 0.5), (1, 0))), "E": (((1, 1), (0, 1), (0, 0), (1, 0)), ((0, 0.5), (0.8, 0.5))),
           "S": (((1, 1), (0, 1), (0, 0.5), (1, 0.5), (1, 0), (0, 0)),)}
    for n, ch in enumerate("TICKETS"):
        xl = KX + 0.285 - 0.083 * n
        for line in _ST[ch]:
            pts = [(xl - u * 0.055, 2.26 + v * 0.08) for (u, v) in line]
            for k in range(len(pts) - 1):
                tube("BoxOfficeLetter", (pts[k][0], pts[k][1], _tz - 0.002), (pts[k + 1][0], pts[k + 1][1], _tz - 0.002), 0.008, "cn_white", 5)
            for (x, y) in pts:
                ball("BoxOfficeLetter", (x, y, _tz - 0.002), 0.009, "cn_white", 3, 5)
WF_F.box("PosterCase", 5.05, 6.15, 0.9, 2.5, 0.0, 0.06, "cn_gold")
WF_F.box("Poster", 5.13, 6.07, 0.98, 2.42, 0.06, 0.068, "poster2")
for (a, mk) in ((0.6, "poster1"), (9.5, "poster3")):
    WF_F.box("PosterCase", a, a + 1.1, 0.9, 2.5, 0.0, 0.06, "cn_gold")
    WF_F.box("Poster", a + 0.08, a + 1.02, 0.98, 2.42, 0.06, 0.068, mk)
    WF_F.box("PosterLampBase", a + 0.35, a + 0.75, 2.56, 2.64, 0.0, 0.1, "steel_dk")

# ---------------------------------------------------------------- windows, doors
for i, (ax, face, out, a0, a1, y0, y1) in enumerate(S["boarded"]):
    window_boarded(WF(ax, face, out), a0, a1, y0, y1, T, 8200 + i, lit=(i == 1), inside=True)
i = 0
for (W, opens) in ((WF_W, W_OPEN), (WF_E, E_OPEN)):
    for (a0, a1, y0, y1) in opens:
        window_open(W, a0, a1, y0, y1, T, 8300 + i)
        i += 1
doorway(WF_F, DOOR_L[0], DOOR_L[1], 2.4, T, mk="cn_gold", step=0.6, state="empty")
doorway(WF_F, DOOR_R[0], DOOR_R[1], 2.4, T, mk="cn_gold", step=0.6, state="empty")
doorway(WF("x", LZ, -1), AUD_L[0], AUD_L[1], 2.4, T, mk="city_wood_dark", state="working", paint="paintwood_red")
doorway(WF("x", LZ, -1), AUD_R[0], AUD_R[1], 2.4, T, mk="city_wood_dark", state="broken")
doorway(WF_W, EXIT_W[0], EXIT_W[1], 2.3, T, mk="frame", step=0.6, state="working", paint="doorpaint_red")
WF_W.inner(T).box("ExitSign", 10.1, 10.7, 2.45, 2.67, 0.0, 0.08, "exit")
WF("x", AZ, 1).box("ExitSign", 1.4, 2.0, 2.55, 2.77, 0.0, 0.08, "exit")
WF_W.box("ExitLampBase", 10.26, 10.54, 2.5, 2.68, 0.0, 0.06, "steel_dk")
WF_W.box("ExitLampGlass", 10.3, 10.5, 2.52, 2.66, 0.06, 0.12, "sec_light")

# ---------------------------------------------------------------- blown wall, slide hole
ragged_breach(WF_E, ragged_rects(BLOWN_E, 8401), 8402, "brick", "city_stucco")
for _q in BLOWN_E:
    glass_record(WF_E, *_q, T, "hole")   # openings_check: a real hole, open in collision too
ragged_breach(WF_E.inner(T), ragged_rects(BLOWN_E, 8403), 8404, "brick", "city_velvet")
rubble((X1 + 0.9, 0.0, 8.1), 1.2, 8411, n=13, h=0.3)
rubble((X1 - 1.0, 0.0, 8.2), 0.6, 8412, n=7, h=0.2)
r = rnd(8421)
for k in range(14):
    side = r.choice(("l", "r", "t", "t"))
    if side == "t":
        a, y = r.uniform(SLIDE_HOLE[0], SLIDE_HOLE[1]), SLIDE_HOLE[3] + r.uniform(0.0, 0.1)
    else:
        a, y = (SLIDE_HOLE[0] - r.uniform(0.0, 0.07)) if side == "l" else (SLIDE_HOLE[1] + r.uniform(0.0, 0.07)), r.uniform(0.2, SLIDE_HOLE[3])
    for W in (WF_B, WF_B.inner(T)):
        W.obox("BrokenBrick", a, y, 0.02, r.uniform(0.07, 0.12), r.uniform(0.03, 0.045), 0.02, r.choice(("brick", "brick_dk")), tilt=r.uniform(-18, 18))
for (a, sd) in ((1.7, 31), (2.6, 32), (3.5, 34)):
    tuft("Weeds", WF_B.P(a, 0.0, 0.5), 0.75, 8430 + sd)

# ---------------------------------------------------------------- the screen, torn in two
SZ = 12.3   # its front face; the slide hole comes out in the gap behind it
with clutter("Screen", col=("box", ("ScreenHalf",)), separate=True):
    box("ScreenHalf", 1.3, 4.7, 1.0, 5.6, SZ, SZ + 0.06, "cn_cloth", collide=False)
    box("ScreenHalf", 6.9, 9.9, 1.0, 5.6, SZ, SZ + 0.06, "cn_cloth", collide=False)
box("ScreenFrame", 1.15, 10.05, 5.6, 5.8, SZ - 0.04, SZ + 0.1, "cn_dark", collide=False)
box("ScreenFrame", 1.15, 4.7, 0.85, 1.0, SZ - 0.04, SZ + 0.1, "cn_dark", collide=False)
box("ScreenFrame", 6.9, 10.05, 0.85, 1.0, SZ - 0.04, SZ + 0.1, "cn_dark", collide=False)
for x in (1.15, 9.9):
    box("ScreenPost", x, x + 0.15, 0.015, 5.8, SZ - 0.04, SZ + 0.1, "cn_dark", collide=False)
    tube("ScreenStay", (x + 0.075, 5.7, SZ + 0.1), (x + 0.075, 5.7, Z1 - T), 0.03, "steel_dk", 6)
for x in (4.62, 6.9):
    box("ScreenPost", x, x + 0.08, 0.015, 1.0, SZ - 0.02, SZ + 0.08, "cn_dark", collide=False)
# torn strips hanging in the gap
r = rnd(8501)
for k in range(7):
    x = 4.78 + 0.3 * k
    L = r.uniform(0.5, 2.2)
    obox("ScreenStrip", (x + 0.12, 5.6 - L / 2, SZ + 0.02 + 0.004 * k), (0.12, L / 2, 0.008), "cn_cloth", roll=r.uniform(-5, 5), pivot=(x + 0.12, 5.6, SZ + 0.02))
obox("ScreenFallen", (5.9, 0.03, 11.7), (0.9, 0.012, 0.42), "cn_cloth", yaw=10)   # clear of the front row's feet
# red curtains bunched at each side, a gold pelmet over the frame
for (x0, x1) in ((0.45, 1.15), (10.05, 10.75)):
    for k in range(3):
        xa = x0 + (x1 - x0) * k / 3
        tube("Curtain", (xa + 0.12, 0.03 + 0.02 * k, SZ - 0.12 - 0.03 * (k % 2)), (xa + 0.12, 6.1 + 0.03 * k, SZ - 0.12 - 0.03 * (k % 2)), 0.13, "cn_red" if k != 1 else "cn_red_dk", 8)
box("Pelmet", 0.4, 10.8, 6.0, 6.5, SZ - 0.3, SZ - 0.08, "cn_red_dk", collide=False)
box("PelmetTrim", 0.4, 10.8, 5.98, 6.06, SZ - 0.32, SZ - 0.3, "cn_gold", collide=False)
# speakers behind the screen
for x in (3.9, 7.3):
    box("Speaker", x - 0.4, x + 0.4, 0.015, 1.5, Z1 - T - 0.5, Z1 - T - 0.01, "cn_dark", collide=False)
    tube("SpeakerCone", (x, 0.9, Z1 - T - 0.5), (x, 0.9, Z1 - T - 0.53), 0.28, "steel_dk", 12)

# ---------------------------------------------------------------- the caved roof
def _torn_edge(hole, y, seed, top):
    x0, x1, z0, z1 = hole
    r = rnd(seed)
    for (ax, e, u0, u1, s) in (("x", z0, x0, x1, -1), ("x", z1, x0, x1, 1), ("z", x0, z0, z1, -1), ("z", x1, z0, z1, 1)):
        u = u0 + 0.1
        while u < u1 - 0.1:
            L = r.uniform(0.3, 0.7)
            jut = r.uniform(0.04, 0.22)
            mid = u + L / 2
            c = (mid, y - 0.14, e - s * jut / 2) if ax == "x" else (e - s * jut / 2, y - 0.14, mid)
            h = (L / 2, 0.12, jut / 2 + 0.06) if ax == "x" else (jut / 2 + 0.06, 0.12, L / 2)
            tip = r.uniform(8, 26) * (1 if s < 0 else -1)
            # a broken piece of the slab itself: its concrete with the slab's own finish still
            # on top (roofing on a roof, the floor's on a floor), both tipped about one center
            pit, rol = (tip if ax == "x" else 0), (-tip if ax == "z" else 0)
            obox("SlabEdge", (c[0], c[1] - 0.025, c[2]), (h[0], 0.095, h[2]), "city_concrete", pitch=pit, roll=rol, pivot=c)
            obox("SlabEdgeTop", (c[0], c[1] + 0.095, c[2]), (h[0] + 0.004, 0.025, h[2] + 0.004), top, pitch=pit, roll=rol, pivot=c)
            if top == "city_roof_tar" and r.random() < 0.45:   # torn roofing hanging in off the break
                fl = r.uniform(0.18, 0.34)
                fc = (mid, y - 0.03, e - s * (jut + fl / 2)) if ax == "x" else (e - s * (jut + fl / 2), y - 0.03, mid)
                fh = (L / 2 - 0.04, 0.008, fl / 2) if ax == "x" else (fl / 2, 0.008, L / 2 - 0.04)
                fp = (mid, y - 0.03, e - s * jut) if ax == "x" else (e - s * jut, y - 0.03, mid)
                ft = r.uniform(25, 55) * (1 if s < 0 else -1)
                obox("RoofFlap", fc, fh, "city_roof_tar", pitch=ft if ax == "x" else 0, roll=-ft if ax == "z" else 0, pivot=fp)
            if r.random() < 0.6:
                p = (mid, y - 0.2, e) if ax == "x" else (e, y - 0.2, mid)
                q = (p[0] + (0 if ax == "x" else -s * r.uniform(0.2, 0.5)), p[1] - r.uniform(0.3, 0.9), p[2] + (-s * r.uniform(0.2, 0.5) if ax == "x" else 0))
                tube("Rebar", p, q, 0.014, "rust", 4)
            u += L


_torn_edge(CAVE, ROOF, 8601, "city_roof_tar")
# the fallen roof: a heap of slab pieces and a bent truss across the middle seats
with clutter("FallenRoof", col=("hull", ("RoofChunk",)), separate=True):
    obox("RoofChunk", (5.0, 0.35, 8.1), (1.0, 0.14, 0.8), "city_concrete", yaw=14, pitch=16)
    obox("RoofChunk", (6.3, 0.3, 9.0), (0.8, 0.14, 0.7), "city_concrete", yaw=-22, roll=14)
    obox("RoofChunk", (5.6, 0.62, 8.6), (0.7, 0.12, 0.6), "city_roof_tar", yaw=40, pitch=-12)
rubble((5.6, 0.0, 8.5), 1.6, 8611, n=18, h=0.35)
tube("FallenTruss", (4.0, 0.25, 9.6), (7.2, 1.5, 7.4), 0.05, "rust", 6)
tube("FallenTruss", (4.1, 0.2, 9.2), (7.3, 1.2, 7.1), 0.05, "rust", 6)
for k in range(4):
    t0 = k / 4 + 0.1
    tube("FallenTrussWeb", (4.0 + 3.2 * t0, 0.25 + 1.25 * t0, 9.6 - 2.2 * t0), (4.1 + 3.2 * t0 + 0.3, 0.2 + 1.0 * t0 + 0.2, 9.2 - 2.1 * t0 - 0.2), 0.025, "rust", 5)

# ---------------------------------------------------------------- the auditorium's walls and floor
WAw = WF("z", T, 1)
WAe = WF("z", X1 - T, -1)
for (W, spans) in ((WAw, ((5.0, 6.6), (7.2, 9.4), (11.3, 12.0))), (WAe, ((5.0, 6.2), (10.2, 12.0)))):
    for (a0, a1) in spans:    # gold-framed panels and a dado rail
        W.box("WallPanel", a0, a1, 4.3, 6.6, 0.0, 0.025, "city_velvet")
        for (b0, b1, y0, y1) in ((a0, a1, 4.3, 4.36), (a0, a1, 6.54, 6.6), (a0, a0 + 0.06, 4.36, 6.54), (a1 - 0.06, a1, 4.36, 6.54)):
            W.box("WallPanelTrim", b0, b1, y0, y1, 0.025, 0.04, "cn_gold")
for (W, lamps) in ((WAw, (5.8, 8.3)), (WAe, (5.6, 11.1))):   # sconces, their bulbs in the shades
    for k, a in enumerate(lamps):
        W.box("SconceBack", a - 0.1, a + 0.1, 2.6, 3.0, 0.0, 0.03, "cn_gold")
        W.tube("SconceShade", (a, 2.72, 0.12), (a, 2.98, 0.12), 0.09, "bulb_dead" if (W is WAe and k == 0) else "lit", sides=8)
        if not (W is WAe and k == 0):
            fixture_light("bulb", W.P(a, 2.85, 0.12), "flicker" if (W is WAw and k == 1) else "on", rng=5.0)
# aisle lights low on the walls, a strip of worn carpet down each aisle
box("AisleRunner", 0.7, 2.7, 0.015, 0.022, AZ + 0.3, 11.6, "city_carpet_rust", collide=False)
box("AisleRunner", 8.5, 10.5, 0.015, 0.022, AZ + 0.3, 6.2, "city_carpet_rust", collide=False)
r = rnd(8701)
for p in range(18):   # popcorn tubs, cups and paper between the rows
    px, pz, yaw = r.uniform(0.7, 10.5), r.uniform(AZ + 0.5, 11.8), r.uniform(0, 180)
    if clear_of(SPOTS, px, 0.0, pz) and not (3.6 < px < 7.6 and 6.6 < pz < 10.4) and not (px > 9.6 and 6.3 < pz < 9.9):
        if p % 3 == 0:
            tube("PopcornTub", (px, 0.022, pz), (px, 0.2, pz), 0.07, "cn_red", 8)
        else:
            obox("Paper", (px, 0.03, pz), (0.11, 0.002, 0.15), "paper", yaw=yaw)

# ---------------------------------------------------------------- the lobby
WLf = WF("x", T, 1)           # the front wall, inside
WLb = WF("x", LZ, -1)         # the auditorium wall, lobby side
WLb.box("MenuBoard", 4.2, 7.0, 2.3, 3.1, 0.0, 0.04, "cn_dark")
for row in range(3):
    WLb.box("MenuLine", 4.35, 4.35 + r.uniform(1.2, 2.3), 2.86 - 0.2 * row, 2.92 - 0.2 * row, 0.04, 0.046, "cn_white")
for (a, mk) in ((2.9, "poster2"), (7.5, "poster1")):
    WLb.box("PosterCase", a, a + 1.0, 0.9, 2.3, 0.0, 0.05, "cn_gold")
    WLb.box("Poster", a + 0.07, a + 0.93, 0.97, 2.23, 0.05, 0.058, mk)
WLf.box("NowShowing", 0.7, 2.5, 1.1, 2.3, 0.0, 0.04, "cn_gold")
WLf.box("Poster", 0.78, 2.42, 1.18, 2.22, 0.04, 0.048, "poster3")
# rope posts toppled by the doors, a strip of red runner from each street door
for (x0, x1) in ((DOOR_L[0] + 0.1, DOOR_L[1] - 0.1), (DOOR_R[0] + 0.1, DOOR_R[1] - 0.1)):
    box("Runner", x0, x1, 0.015, 0.022, T + 0.05, 3.0, "cn_red_dk", collide=False)
for (x, z, fallen) in ((2.7, 2.6, False), (4.7, 2.6, True), (8.5, 2.4, False)):
    if fallen:
        tube("RopePost", (x, 0.05, z), (x + 0.85, 0.05, z + 0.3), 0.03, "cn_gold", 6)
    else:
        tube("RopePostBase", (x, 0.015, z), (x, 0.05, z), 0.14, "cn_gold", 10)
        tube("RopePost", (x, 0.05, z), (x, 0.95, z), 0.03, "cn_gold", 6)
        ball("RopePostKnob", (x, 0.97, z), 0.05, "cn_gold", 4, 8)
tube("Rope", (2.7, 0.9, 2.6), (3.7, 0.3, 2.6), 0.018, "cn_red", 5)
r = rnd(8801)
for p in range(10):
    px, pz, yaw = r.uniform(0.7, 10.5), r.uniform(0.7, 3.8), r.uniform(0, 180)
    if clear_of(SPOTS, px, 0.0, pz) and not (2.9 < px < 4.5 and pz < 3.1) and not (6.7 < px < 8.3 and pz < 3.1):
        obox("Paper", (px, 0.03, pz), (0.11, 0.002, 0.15), "paper", yaw=yaw)

# ---------------------------------------------------------------- the projection booth (sealed; seen through its windows)
box("FloorPlate", T, X1 - T, 4.0, 4.012, T, LZ, "city_lino", collide=False)
with clutter("Projector", col=("box", ("ProjectorStand", "Projector")), separate=True):   # solid, like it looks
    rbox("ProjectorStand", 5.2, 6.0, 4.04, 4.9, 2.9, 3.6, 0.03, "cn_dark")
    rbox("Projector", 5.25, 5.95, 4.9, 5.5, 2.7, 3.7, 0.06, "steel")
box("ProjectorFoot", 5.25, 5.95, 4.012, 4.04, 2.95, 3.55, "steel_dk", collide=False)
tube("ProjectorLens", (5.6, 5.2, 3.7), (5.6, 5.2, 4.0), 0.09, "cn_chrome", 10)
for (y, z) in ((5.75, 2.95), (5.75, 3.45)):
    tube("FilmReel", (5.55, y, z), (5.65, y, z), 0.22, "cn_can", 14)
WF("x", LZ, -1).box("ProjectorPort", 5.35, 5.85, 5.0, 5.4, 0.0, 0.03, "cn_dark")
WF("x", AZ, 1).box("ProjectorPort", 5.35, 5.85, 5.0, 5.4, 0.0, 0.03, "cn_dark")
for k in range(5):
    tube("FilmCan", (1.2 + 0.05 * (k % 2), 4.012 + 0.07 * k, 3.4), (1.2 + 0.05 * (k % 2), 4.08 + 0.07 * k, 3.4), 0.2, "cn_can", 12)
with clutter("BoothBench", col=("box", ("BoothBench",)), separate=True):   # the rewind bench: solid
    rbox("BoothBench", 8.0, 10.6, 4.04, 5.06, 3.75, LZ - 0.02, 0.03, "city_wood_dark")
    for x in (8.06, 10.46):
        box("BoothBenchFoot", x, x + 0.08, 4.012, 4.04, 3.8, LZ - 0.08, "steel_dk", collide=False)
for k in range(6):
    tube("FilmCan", (8.25 + 0.4 * k, 5.06, 3.98), (8.25 + 0.4 * k, 5.12, 3.98), 0.17, "cn_can", 12)


# ---------------------------------------------------------------- lights
def dome_lamp(x, y, z, state="on", rng=5.5, **kw):
    """A ceiling dome lamp, its bulb in the glass; state "dead" leaves it dark."""
    tube("DomeBase", (x, y, z), (x, y - 0.035, z), 0.17, "fixture", 12)
    ball("DomeGlass", (x, y - 0.07, z), 0.13, "bulb_dead" if state == "dead" else "lit", 4, 12)
    if state != "dead":
        fixture_light("bulb", (x, y - 0.1, z), state, rng=rng, **kw)


def chandelier(x, z, y, state="on"):
    """The lobby's chandelier: a brass stem and ring, glass bulbs round it, the light in the ring."""
    tube("ChandelierStem", (x, y, z), (x, y - 0.55, z), 0.02, "cn_gold", 6)
    tube("ChandelierRing", (x, y - 0.55, z), (x, y - 0.62, z), 0.38, "cn_gold", 14)
    for k in range(8):
        a = math.pi * 2 * k / 8
        ball("ChandelierBulb", (x + 0.34 * math.cos(a), y - 0.68, z + 0.34 * math.sin(a)), 0.055, "lit" if state != "dead" and k != 3 else "bulb_dead", 4, 8)
    if state != "dead":
        fixture_light("bulb", (x, y - 0.68, z), state, rng=7.0, shadow=True)


chandelier(5.6, 2.2, 3.7)
dome_lamp(1.6, 3.7, 2.2, "flicker", rng=4.5)
dome_lamp(9.6, 3.7, 2.2, "dead")
dome_lamp(3.0, 7.7, 2.2, "on", rng=6.0)      # the booth
dome_lamp(8.4, 7.7, 2.2, "dead")
dome_lamp(2.0, 7.7, 6.2, "on", rng=8.0)      # house lights over the aisles
dome_lamp(9.2, 7.7, 11.0, "blink", rng=8.0)
dome_lamp(2.0, 7.7, 11.2, "dead")

# ---------------------------------------------------------------- pipes, vines, weeds, grime, the roof
downpipe(WF_B, 6.0, TOP - 0.55)
downpipe(WF_W, 6.0, TOP - 0.55)
downpipe(WF_E, 11.6, TOP - 0.55)
vine(WF_B, 9.4, 0.1, 6.0, 8908, spread=0.6)
vine(WF_W, 8.0, 0.1, 5.0, 8909, spread=0.6)
for (W, a0, a1, s) in ((WF_B, 4.0, X1, 8911), (WF_W, 0.0, 9.6, 8912), (WF_E, 0.0, 6.0, 8913), (WF_E, 10.2, Z1, 8914)):
    weeds_along(W, a0, a1, s)
r = rnd(8921)
for (W, a0, a1) in ((WF_B, 0.0, X1), (WF_W, 0.0, Z1), (WF_E, 0.0, 5.8), (WF_E, 10.4, Z1)):
    a = a0 + 0.5
    while a < a1 - 0.9:
        w = r.uniform(0.3, 0.9)
        streak(W, a, a + w, TOP - 0.55 - r.uniform(1.0, 2.6), TOP - 0.86, 0.06)
        a += w + r.uniform(0.9, 2.6)
for (x, z) in ((2.0, 2.0), (9.0, 2.4), (2.2, 11.6), (9.2, 11.4)):
    tube("Vent", (x, ROOF, z), (x, ROOF + 0.3, z), 0.09, "steel", 8)
    obox("VentCap", (x, ROOF + 0.34, z), (0.17, 0.04, 0.17), "steel", yaw=22)
for (x, z) in ((0.8, 0.8), (10.4, 12.8), (0.8, 12.8)):
    box("Drain", x - 0.15, x + 0.15, ROOF, ROOF + 0.02, z - 0.15, z + 0.15, "steel_dk", collide=False)
box("Puddle", 7.8, 9.8, ROOF + 0.008, ROOF + 0.01, 3.4, 5.0, "city_grime", collide=False)
