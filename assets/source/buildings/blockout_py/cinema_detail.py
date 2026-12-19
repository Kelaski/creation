# THE RIALTO, detail pass. Run from cinema.py after the collision pieces exist
# (start(..., detail=True)): this file paints the visible shells and adds visual detail and the
# solid clutter (the torn screen, the fallen roof, the box office's poster cases). Godot world
# coordinates (lib.py). Names used from cinema.py: T, X1, Z1, LZ, ROOF, TOP, MARQ, MARQ_Y,
# MARQ_TOP, the openings and WIN_* tables.
CITY.update({"carpet_purple": ("plaster", 2.0, (0.42, 0.24, 0.58)), "plaster_rose": ("plaster", 0.5, (1.0, 0.84, 0.80)),
             "stucco": ("plaster", 0.5, (0.80, 0.84, 0.88)), "marble": ("marble", 0.5, (1.0, 0.98, 0.94)), "panel_white": ("metal", 0.3, (0.96, 0.95, 0.90)),
             "panel_dark": ("metal", 0.3, (0.20, 0.19, 0.28)), "velvet": ("plaster", 2.0, (0.60, 0.16, 0.44)), "tile_black": ("tile", 1.0, (0.24, 0.22, 0.32)),
             "carpet_rust": ("fabric", 0.6, (0.62, 0.34, 0.26)), "plaster_night": ("plaster", 0.5, (0.36, 0.36, 0.62)), "walnut": ("walnut", 0.5, (1, 1, 1)), "oak": ("oak", 0.5, (1, 1, 1)),
             "plaster_aqua": ("plaster", 0.5, (0.66, 0.84, 0.82))})
COLORS.update(roles({"cn_red": "red", "cn_red_dk": "red_dk", "cn_gold": "brass", "cn_chrome": "chrome", "cn_dark": "trim_charcoal",
                     "cn_white": "trim_white", "cn_cloth": "trim_white", "cn_can": "chrome"}))
AZ = LZ + T  # the auditorium's front wall, inside face


exec(open(ROOT + "assets/source/buildings/hand_py/bldkit.py", encoding="utf-8").read())


# ---------------------------------------------------------------- shells: cut, then paint
def _indoors(p):
    return T < p.x < X1 - T and T < p.z < Z1 - T and p.y < ROOF


def _rule(shell, base, c, n):
    if n.y < -0.9 and c.y < 0.01:
        return None
    if base == "RoofMarquee":
        return "city_panel_dark"   # under its tin, enamel and glass (hand_py)
    if shell in ("wall", "inner"):
        if n.y > 0.9:
            return "city_concrete"
        if shell == "wall" and not _indoors(c + n * 0.05):
            return "city_brick"
        if c.z + n.z * 0.05 < LZ + 0.15:   # the lobby, the booth over it
            if c.y > 4.0:
                return "city_plaster"
            return "city_walnut" if c.y < 1.0 else "city_plaster_cream"
        return ("city_walnut" if c.y < 1.0 else "city_velvet") if c.y < 4.0 else "city_plaster_night"   # a night sky over the hangings
    if shell == "floor":
        if n.y > 0.9:
            return "city_wood"
        return "city_plaster_cream" if n.y < -0.9 else "city_concrete"
    if shell == "roof":
        if n.y > 0.9:
            return "city_roof_tar"
        return ("city_plaster_night" if c.z > LZ else "city_plaster") if n.y < -0.9 else "city_concrete"
    return "city_concrete"


_walls = [o for o in shells() if o["shell"] in ("wall", "inner")]
cut_levels(_walls, (1.0, 4.0))
cut_shells(_walls + [o for o in shells() if o["shell"] == "roof"], (0.0, 0.0, LZ + 0.15), (0.0, 0.0, 1.0))   # the lobby's finish ends at the dividing wall
paint_shells(_rule)
settle_shells()
SPOTS = furniture_spots("cinema")

box("FloorPlate", T, X1 - T, 0.0, 0.015, T, LZ, "city_carpet_rust", collide=False)
box("FloorPlate", T, X1 - T, 0.0, 0.015, AZ, Z1 - T, "city_concrete", collide=False)

# ---------------------------------------------------------------- facades
WF_F = WF("x", 0.0, -1)
WF_B = WF("x", Z1, 1)
WF_W = WF("z", 0.0, -1)
WF_E = WF("z", X1, 1)


def _grow(rects, m=0.14):
    return [(a - m, b + m, c - m, d + m) for (a, b, c, d) in rects]


def _slots(side):
    return [(c - WIN_W, c + WIN_W, 4 * f + 1.0, 4 * f + 2.4) for (s, f, c) in WIN_SLOTS if s == side]


exec(open(ROOT + "assets/source/buildings/hand_py/cinema.py", encoding="utf-8").read())
c_outside()
c_marquee()
# The box office: a round kiosk under the marquee, between the two doors (hand_py/cinema.py).
KX, KZ, KR = 5.6, -0.66, 0.52


def _kring(r, y, n=8, a0=22.5):
    return [(KX + r * math.sin(math.radians(a0 + 360.0 / n * i)), y, KZ - r * math.cos(math.radians(a0 + 360.0 / n * i))) for i in range(n)]


c_boxoffice()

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
WF_W.box("ExitLampBase", 10.26, 10.54, 2.5, 2.68, 0.0, 0.06, "steel_dk")
WF_W.box("ExitLampGlass", 10.3, 10.5, 2.52, 2.66, 0.06, 0.12, "sec_light")

# ---------------------------------------------------------------- blown wall, slide hole
ragged_breach(WF_E, ragged_rects(BLOWN_E, 8401), 8402, "brick", "city_brick")
for _q in BLOWN_E:
    glass_record(WF_E, *_q, T, "hole")   # openings_check: a real hole, open in collision too
ragged_breach(WF_E.inner(T), ragged_rects(BLOWN_E, 8403), 8406, "brick", "city_velvet")
for o in [o for o in bpy.data.objects if o.name.startswith("LooseBrick")]:      # they overlap: one tone, so nothing flickers
    for q in range(len(o.data.materials)):
        o.data.materials[q] = mat("brick")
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
        e = (k * 5 % 7) * 0.0055          # each stands out its own amount: they overlap
        W.obox("BrokenBrick", a, y, 0.02, r.uniform(0.07, 0.12), r.uniform(0.03, 0.045), 0.02 + e, (r.choice((0, 1)), "brick")[1], tilt=r.uniform(-18, 18))
for (a, sd) in ((1.7, 31), (2.6, 32), (3.5, 34)):
    tuft("Weeds", WF_B.P(a, 0.0, 0.5), 0.75, 8430 + sd)

# ---------------------------------------------------------------- the screen, torn in two
SZ = 12.3   # its front face; the slide hole comes out in the gap behind it
c_screen(SZ)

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
c_fallen()
rubble((5.6, 0.0, 8.5), 1.6, 8611, n=18, h=0.35)

# ---------------------------------------------------------------- the auditorium's walls and floor
c_auditorium()
r = rnd(8701)
for p in range(18):   # popcorn tubs, cups and paper between the rows
    px, pz, yaw = r.uniform(0.7, 10.5), r.uniform(AZ + 0.5, 11.8), r.uniform(0, 180)
    if clear_of(SPOTS, px, 0.0, pz) and not (3.6 < px < 7.6 and 6.6 < pz < 10.4) and not (px > 9.6 and 6.3 < pz < 9.9):
        if p % 3 == 0:
            tube("PopcornTub", (px, 0.022, pz), (px, 0.2, pz), 0.07, "cn_red", 8)
        else:
            obox("Paper", (px, 0.03, pz), (0.11, 0.002, 0.15), "paper", yaw=yaw)

# ---------------------------------------------------------------- the lobby
c_lobby()
r = rnd(8801)
for p in range(10):
    px, pz, yaw = r.uniform(0.7, 10.5), r.uniform(0.7, 3.8), r.uniform(0, 180)
    if clear_of(SPOTS, px, 0.0, pz) and not (2.9 < px < 4.5 and pz < 3.1) and not (6.7 < px < 8.3 and pz < 3.1):
        obox("Paper", (px, 0.03, pz), (0.11, 0.002, 0.15), "paper", yaw=yaw)

# ---------------------------------------------------------------- the projection booth (sealed; seen through its windows)
box("FloorPlate", T, X1 - T, 4.0, 4.012, T, LZ, "city_lino", collide=False)
c_booth()

# ---------------------------------------------------------------- lights
c_chandelier(5.6, 2.2, 3.7)
c_dome(1.6, 3.7, 2.2, "flicker", rng=4.5)
c_dome(9.6, 3.7, 2.2, "dead")
c_dome(3.0, 7.7, 2.2, "on", rng=6.0)      # the booth
c_dome(8.4, 7.7, 2.2, "dead")
c_dome(2.0, 7.7, 6.2, "on", rng=8.0)      # house lights over the aisles
c_dome(9.2, 7.7, 11.0, "blink", rng=8.0)
c_dome(2.0, 7.7, 11.2, "dead")

# ---------------------------------------------------------------- pipes, vines, weeds, grime, the roof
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
c_roof()
box("Puddle", 7.8, 9.8, ROOF + 0.008, ROOF + 0.01, 3.4, 5.0, "city_grime", collide=False)
