# STARLITE MOTEL, detail pass. Run from motel.py after the collision pieces exist
# (start(..., detail=True)): this file paints the visible shells and adds visual detail and the
# solid clutter (rubble, AC units). Godot world coordinates (lib.py). Names used from motel.py:
# T, X1, Z1, WX, CZ, TOP, ROOMS, PARTS, LA, LB, S0, S1, HATCH, BALC, RAIL_GAP, POSTS, the
# openings and WIN_* tables.
CITY.update({
    "plaster_salmon": ("plaster", 0.5, (0.96, 0.70, 0.62)),
    "plaster_aqua": ("plaster", 0.5, (0.56, 0.84, 0.80)),
    "carpet_rust": ("fabric", 0.6, (0.62, 0.34, 0.26)),
    "carpet_teal": ("fabric", 0.6, (0.30, 0.50, 0.50)),
})
COLORS.update(roles({"rail": "trim_green", "trim_w": "trim_white", "key": "brass", "curtain_a": "orange", "curtain_b": "trim_green",
                     "tv": "trim_charcoal", "ice": "wall_sky", "brassy": "brass"}))


# ---------------------------------------------------------------- shells: cut, then paint
def _indoors(p):
    if p.y > 8.0:
        return False
    in_bar = T < p.x < WX + T and CZ + T < p.z < Z1 - T
    in_wing = WX + T < p.x < X1 - T and T < p.z < Z1 - T
    return in_bar or in_wing


def _rule(shell, base, c, n):
    if shell == "ramp" or base == "WallRail":
        return None  # visible steps and railings replace them
    if n.y < -0.9 and c.y < 0.01:
        return None
    if base == "Post":
        return "city_paintwood"
    if base == "FloorBalcony":
        return "city_concrete" if n.y > 0.9 else "city_plaster"
    if shell in ("wall", "inner"):
        if n.y > 0.9:
            return "city_concrete"
        if shell == "wall" and not _indoors(c + n * 0.05):
            return "city_plaster_salmon"
        rel = c.y - 4.0 * math.floor(c.y / 4.0)
        return "city_plaster_aqua" if rel < 1.0 else "city_plaster_cream"
    if shell in ("floor", "roof"):
        if n.y > 0.9:
            if shell == "roof":
                return "city_roof_tar"
            return "city_carpet_rust" if c.x < WX + T else "city_lino"
        return "city_plaster" if n.y < -0.9 else "city_concrete"
    return "city_concrete"


_walls = [o for o in shells() if o["shell"] in ("wall", "inner")]
cut_levels(_walls, (1.0, 4.0, 5.0, 8.0))
paint_shells(_rule)
settle_shells()
SPOTS = furniture_spots("motel")

# Ground-floor finishes (1.5 cm plates): carpet in the rooms, lino in the lobby and office.
for k, (x0, x1) in enumerate(ROOMS):
    box("FloorPlate", x0, x1 if k < 2 else WX, 0.0, 0.015, CZ + T, Z1 - T, "city_carpet_teal" if k == 1 else "city_carpet_rust", collide=False)
box("FloorPlate", WX + T, X1 - T, 0.0, 0.015, T, 9.1, "city_lino", collide=False)
box("FloorPlate", WX + T, LA[0], 0.0, 0.015, 9.4, Z1 - T, "city_lino", collide=False)
box("FloorPlate", LA[0], X1 - T, 0.0, 0.015, 9.1, S0, "city_lino", collide=False)
# The covered walk under the balcony: a concrete strip.
box("WalkPlate", 0.0, WX, 0.0, 0.015, BALC[2] - 0.2, CZ, "city_concrete", collide=False)

# ---------------------------------------------------------------- stairs
stairs("z", LA[0], LA[1], S0, S1, 0.0, 4.0)
stairs("z", LB[0], LB[1], S1, S0, 4.0, 8.0)
box("Handrail", 16.01, 16.19, 5.0, 5.05, S0 - 0.02, S1 + 0.02, "city_wood_dark", collide=False)
for z in (S0 + 0.1, S1 - 0.1):
    box("Newel", 16.0, 16.2, 3.99, 5.12, z - 0.1, z + 0.1, "city_wood_dark", collide=False)
# The roof hatch: a curb and a pipe rail round the stair hole.
for (x0, x1, z0, z1) in ((HATCH[0] - 0.1, HATCH[0], HATCH[2], HATCH[3]), (HATCH[1], HATCH[1] + 0.1, HATCH[2], HATCH[3]),
                         (HATCH[0] - 0.1, HATCH[1] + 0.1, HATCH[3], HATCH[3] + 0.1)):
    box("HatchCurb", x0, x1, 8.0, 8.16, z0, z1, "city_concrete", collide=False)
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    if x1 - x0 < 0.2:
        tube("HatchRail", (cx, 8.98, z0 + 0.03), (cx, 8.98, z1 - 0.03), 0.025, "rail", 6)
        for z in (z0 + 0.05, (z0 + z1) / 2, z1 - 0.05):
            tube("HatchPost", (cx, 8.16, z), (cx, 8.98, z), 0.02, "rail", 6)
    else:
        tube("HatchRail", (x0 + 0.03, 8.98, cz), (x1 - 0.03, 8.98, cz), 0.025, "rail", 6)
        tube("HatchRail", (x0 + 0.03, 8.55, cz), (x1 - 0.03, 8.55, cz), 0.015, "rail", 6)

# ---------------------------------------------------------------- facades
WF_F = WF("x", 0.0, -1)     # the wing's street front
WF_B = WF("x", Z1, 1)       # the back
WF_C = WF("x", CZ, -1)      # the bar's court wall
WF_E = WF("z", X1, 1)       # the wing's east side
WF_V = WF("z", WX, -1)      # the wing's court wall
WF_W = WF("z", 0.0, -1)     # the bar's west end


def _grow(rects, m=0.14):
    return [(a - m, b + m, c - m, d + m) for (a, b, c, d) in rects]


def facade(W, a0, a1, holes, grow=0.0, cor=None, plinth=True):
    """A white plinth and floor band round the openings, a white coping band under the parapet."""
    if plinth:
        band(W, a0 - grow, a1 + grow, 0.0, 0.35, 0.04, "trim_w", _grow(holes))
    band(W, a0 - grow, a1 + grow, 7.75, 7.95, 0.04, "trim_w", _grow(holes))
    c0, c1 = cor if cor else (a0, a1)
    cornice(W, c0, c1, TOP, T, "city_concrete", grow=grow, ridge=True)


court_doors_r = [(a, b, 4.0 * f, 4.0 * f + 2.3) for ((f, k), (a, b)) in ROOM_DOORS.items()]
facade(WF_F, WX, X1, [DOOR_LOBBY, WIN_LOBBY], 0.05)
facade(WF_B, 0.0, X1, BLOWN_BACK + CORNER_S, 0.05, cor=(CORNER_S[1][1] + 0.2, X1))
facade(WF_C, 0.0, WX, BLOWN_FRONT + court_doors_r, plinth=False)
facade(WF_E, 0.0, Z1, [])
facade(WF_V, 0.0, CZ, [DOOR_COURT, DOOR_BALC])
facade(WF_W, CZ, Z1, [SLIDE_HOLE] + CORNER_W, cor=(CZ, CORNER_W[1][0] - 0.2))
# An aqua stripe along the street front and round the wing, mid-wall.
for (W, a0, a1, holes) in ((WF_F, WX, X1, [DOOR_LOBBY, WIN_LOBBY]), (WF_E, 0.0, Z1, [])):
    band(W, a0, a1, 3.55, 3.95, 0.035, "city_plaster_aqua", _grow(holes))

# ---------------------------------------------------------------- the balcony
# Fascia, the posts' feet and heads, a pipe railing (gone over the blast, its ends bent out, a
# length of it lying in the court), a light under the slab by each ground door.
box("BalcFascia", 0.0, WX, 3.66, 4.03, BALC[2] - 0.04, BALC[2], "trim_w", collide=False)
box("BalcFascia", -0.04, 0.0, 3.66, 4.03, BALC[2] - 0.04, CZ, "trim_w", collide=False)
for x in POSTS:
    rbox("PostFoot", x - 0.16, x + 0.16, 0.0, 0.22, BALC[2] - 0.06, BALC[2] + 0.26, 0.03, "city_concrete")
    rbox("PostHead", x - 0.15, x + 0.15, 3.5, 3.66, BALC[2] - 0.05, BALC[2] + 0.25, 0.03, "trim_w")
RZ = BALC[2] + 0.05
for (x0, x1) in ((0.05, RAIL_GAP[0]), (RAIL_GAP[1], WX - 0.05)):
    for y in (4.98, 4.62, 4.26):
        tube("BalcRail", (x0, y, RZ), (x1, y, RZ), 0.025 if y > 4.9 else 0.016, "rail", 6)
    n = int((x1 - x0) / 1.1) + 1
    for k in range(n + 1):
        x = x0 + (x1 - x0) * k / n
        tube("BalcBaluster", (x, 4.0, RZ), (x, 4.98, RZ), 0.02, "rail", 6)
for y in (4.98, 4.62, 4.26):
    tube("BalcRail", (0.05, y, RZ), (0.05, y, CZ - 0.02), 0.025 if y > 4.9 else 0.016, "rail", 6)
# bent ends at the gap
tube("BalcRailBent", (RAIL_GAP[0], 4.98, RZ), (RAIL_GAP[0] + 0.7, 4.55, RZ - 0.45), 0.025, "rail", 6)
tube("BalcRailBent", (RAIL_GAP[0], 4.62, RZ), (RAIL_GAP[0] + 0.5, 4.2, RZ - 0.3), 0.016, "rail", 6)
tube("BalcRailBent", (RAIL_GAP[1], 4.98, RZ), (RAIL_GAP[1] - 0.6, 4.7, RZ - 0.5), 0.025, "rail", 6)
# the fallen length, flat in the court
for dz in (0.0, 0.36, 0.72):
    tube("BalcRailFallen", (5.4, 0.04, 7.2 + dz), (7.5, 0.04, 6.8 + dz), 0.02, "rail", 6)
for k in range(3):
    x = 5.5 + k * 0.95
    tube("BalcRailFallen", (x, 0.04, 7.18 - 0.19 * k), (x + 0.14, 0.04, 7.9 - 0.19 * k), 0.018, "rail", 6)
# the slab's broken lip over the blast
r = rnd(4101)
x = RAIL_GAP[0] + 0.1
while x < RAIL_GAP[1] - 0.2:
    L = r.uniform(0.25, 0.55)
    obox("SlabEdge", (x + L / 2, 3.86, BALC[2] - 0.03), (L / 2, 0.12, r.uniform(0.04, 0.1)), "city_concrete", pitch=r.uniform(-20, -6))
    if r.random() < 0.6:
        tube("Rebar", (x + L / 2, 3.8, BALC[2]), (x + L / 2 + r.uniform(-0.1, 0.1), 3.8 - r.uniform(0.2, 0.5), BALC[2] - r.uniform(0.15, 0.4)), 0.012, "rust", 4)
    x += L

# ---------------------------------------------------------------- windows
for i, (ax, face, out, a0, a1, y0, y1) in enumerate(S["boarded"]):
    window_boarded(WF(ax, face, out), a0, a1, y0, y1, T, 4200 + i, lit=(i in (2, 7)), inside=True)
OPEN_SETS = [(WF_B, S_OPEN), (WF_C, C_OPEN), (WF_E, E_OPEN), (WF_V, V_OPEN), (WF_W, W_OPEN)]
i = 0
for (W, opens) in OPEN_SETS:
    for (a0, a1, y0, y1) in opens:
        window_open(W, a0, a1, y0, y1, T, 4300 + i)
        i += 1
window_open(WF_F, WIN_LOBBY[0], WIN_LOBBY[1], WIN_LOBBY[2], WIN_LOBBY[3], T, 4390)
# Wall AC units under two back windows (solid).
# No wall air conditioners here: on the back and the east side each one stood over a spawn.

# ---------------------------------------------------------------- doors
doorway(WF_F, DOOR_LOBBY[0], DOOR_LOBBY[1], 2.4, T, mk="frame", step=0.7, state="empty")
doorway(WF_V, DOOR_COURT[0], DOOR_COURT[1], 2.3, T, mk="frame", step=0.5, state="working", paint="paintwood_green")
doorway(WF_V, DOOR_BALC[0], DOOR_BALC[1], 2.3, T, mk="frame", y=4.0, state="empty")
DOOR_STATE = {(0, 0): "working", (0, 2): "working", (1, 0): "empty", (1, 1): "working", (1, 2): "broken"}
for ((f, k), (a, b)) in ROOM_DOORS.items():
    doorway(WF_C, a, b, 2.3, T, mk="frame", y=4.0 * f, state=DOOR_STATE[(f, k)], paint="paintwood_green")
    plaque(WF_C, b + 0.3, 4.0 * f + 1.65, 0.24, 0.15, mk="gold")  # the room number
    # a bulkhead lamp over the door (motel.tscn lights the live ones)
    live = (f, k) in ((0, 0), (1, 1), (1, 2))
    rbox("DoorLampBase", (a + b) / 2 - 0.13, (a + b) / 2 + 0.13, 4.0 * f + 2.58, 4.0 * f + 2.76, CZ - 0.06, CZ + 0.01, 0.02, "steel_dk")
    rbox("DoorLampGlass", (a + b) / 2 - 0.1, (a + b) / 2 + 0.1, 4.0 * f + 2.6, 4.0 * f + 2.74, CZ - 0.12, CZ - 0.05, 0.03, "sec_light" if live else "bulb_dead")
deco_door(None, 1.2, 2.3 - DOOR_HEAD_GAP, "doorpaint_green", yaw=20, pitch=90, damage=4, centre=(9.9, 4.105, 11.6))  # 203's door, kicked in flat
doorway(WF("z", PARTS[1], -1), LINK[0], LINK[1], 2.3, T, mk="city_wood_dark", state="empty")
doorway(WF("x", 9.1, -1), OFFICE_DOOR[0], OFFICE_DOOR[1], 2.3, T, mk="city_wood_dark", state="empty")
doorway(WF("x", 8.3, 1), DOOR_205[0], DOOR_205[1], 2.3, T, mk="city_wood_dark", y=4.0, state="working", paint="paintwood_green")

# ---------------------------------------------------------------- the blown walls, the slide hole
ragged_breach(WF_C, ragged_rects(BLOWN_FRONT, 4501), 4502, "brick", "city_plaster_salmon")
for _q in BLOWN_FRONT:
    glass_record(WF_C, *_q, T, "hole")   # openings_check: a real hole, open in collision too
ragged_breach(WF_C.inner(T), ragged_rects(BLOWN_FRONT, 4503), 4504, "brick", "city_plaster_cream")
ragged_breach(WF_B, ragged_rects(BLOWN_BACK, 4505), 4506, "brick", "city_plaster_salmon")
for _q in BLOWN_BACK:
    glass_record(WF_B, *_q, T, "hole")   # openings_check: a real hole, open in collision too
ragged_breach(WF_B.inner(T), ragged_rects(BLOWN_BACK, 4507), 4508, "brick", "city_plaster_cream")
rubble((6.4, 0.0, 9.2), 1.0, 4511, n=9, h=0.25)
rubble((10.8, 0.0, Z1 + 0.9), 1.2, 4512, n=12, h=0.28)
rubble((10.6, 0.0, 15.2), 0.8, 4513, n=7, h=0.22)
r = rnd(4521)
for k in range(14):
    side = r.choice(("l", "r", "t", "t"))
    if side == "t":
        a, y = r.uniform(SLIDE_HOLE[0], SLIDE_HOLE[1]), SLIDE_HOLE[3] + r.uniform(0.0, 0.1)
    else:
        a, y = (SLIDE_HOLE[0] - r.uniform(0.0, 0.07)) if side == "l" else (SLIDE_HOLE[1] + r.uniform(0.0, 0.07)), r.uniform(0.2, SLIDE_HOLE[3])
    for W in (WF_W, WF_W.inner(T)):
        W.obox("BrokenBrick", a, y, 0.02, r.uniform(0.07, 0.12), r.uniform(0.03, 0.045), 0.02, r.choice(("brick", "brick_dk")), tilt=r.uniform(-18, 18))
for (a, sd) in ((12.2, 31), (12.8, 32), (13.3, 33), (13.9, 34)):
    tuft("Weeds", WF_W.P(a, 0.0, 0.5), 0.75, 4530 + sd)

# ---------------------------------------------------------------- room 201's torn corner
r = rnd(4551)
for (W, steps) in ((WF_B, CORNER_S), (WF_W, CORNER_W)):
    for (a0, a1, y0, _y1) in steps:
        for k in range(int((a1 - a0) / 0.22)):
            a = a0 + 0.1 + k * 0.22
            for V in (W, W.inner(T)):
                V.obox("BrokenBrick", a, y0 + r.uniform(-0.03, 0.05), 0.02, 0.1, r.uniform(0.03, 0.05), 0.02, r.choice(("brick", "brick_dk")), tilt=r.uniform(-14, 14))
for k in range(6):
    x = r.uniform(CORNER[0] + 0.2, CORNER[1] - 0.2)
    tube("Rebar", (x, 7.85, CORNER[2]), (x + r.uniform(-0.15, 0.15), 7.85 - r.uniform(0.2, 0.55), CORNER[2] + r.uniform(0.15, 0.45)), 0.012, "rust", 4)
    z = r.uniform(CORNER[2] + 0.2, CORNER[3] - 0.2)
    tube("Rebar", (CORNER[1], 7.85, z), (CORNER[1] - r.uniform(0.15, 0.45), 7.85 - r.uniform(0.2, 0.55), z + r.uniform(-0.15, 0.15)), 0.012, "rust", 4)
obox("HangingSlab", (1.9, 7.85, CORNER[2] + 0.35), (0.7, 0.12, 0.35), "city_concrete", pitch=48, pivot=(1.9, 7.85, CORNER[2]))
rubble((1.7, 4.0, 14.9), 1.0, 4552, n=11, h=0.3)
rubble((0.5, 0.0, Z1 + 0.9), 0.9, 4553, n=10, h=0.3)   # behind the corner, off the side street's pavement

# ---------------------------------------------------------------- room 202: the caved roof and floor
def _torn_edge(hole, y, seed, top):
    x0, x1, z0, z1 = hole
    r = rnd(seed)
    for (ax, e, u0, u1, s) in (("x", z0, x0, x1, -1), ("x", z1, x0, x1, 1), ("z", x0, z0, z1, -1), ("z", x1, z0, z1, 1)):
        u = u0 + 0.1
        while u < u1 - 0.1:
            L = r.uniform(0.25, 0.6)
            jut = r.uniform(0.04, 0.2)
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
                q = (p[0] + (0 if ax == "x" else -s * r.uniform(0.2, 0.45)), p[1] - r.uniform(0.2, 0.6), p[2] + (-s * r.uniform(0.2, 0.45) if ax == "x" else 0))
                tube("Rebar", p, q, 0.012, "rust", 4)
            u += L


_torn_edge(CAVE_ROOF, 8.0, 4561, "city_roof_tar")
_torn_edge(CAVE_FLOOR, 4.0, 4562, "city_carpet_rust")
rubble((6.6, 0.0, 12.9), 1.2, 4563, n=15, h=0.34)
rubble((7.75, 4.0, 14.9), 0.6, 4564, n=7, h=0.25)
rubble((5.05, 4.0, 12.6), 0.5, 4565, n=6, h=0.22)   # clear of the door leaf's swing

# ---------------------------------------------------------------- lights
def dome_lamp(x, y, z, state="on", rng=5.5, **kw):
    """A ceiling dome lamp, its bulb in the glass; state "dead" leaves it dark."""
    tube("DomeBase", (x, y, z), (x, y - 0.035, z), 0.17, "fixture", 12)
    ball("DomeGlass", (x, y - 0.07, z), 0.13, "bulb_dead" if state == "dead" else "lit", 4, 12)
    if state != "dead":
        fixture_light("bulb", (x, y - 0.1, z), state, rng=rng, **kw)


for f in range(2):
    ceil = 4.0 * f + 3.7
    for k, (x0, x1) in enumerate(ROOMS):
        cx = (x0 + (x1 if k < 2 else WX)) / 2
        if (f, k) == (1, 1):
            continue  # under the caved roof: daylight only
        st = {(0, 1): "flicker", (1, 0): "dead", (0, 2): "on", (0, 0): "on", (1, 2): "blink"}[(f, k)]
        dome_lamp(cx, ceil, 14.9 if (f, k) == (0, 1) else 12.9, st)
dome_lamp(15.4, 3.7, 4.6, "on", rng=7.0, shadow=True)        # lobby
dome_lamp(14.6, 3.7, 12.6, "flicker")                         # back office
dome_lamp(15.4, 7.7, 4.2, "on")                               # room 205
dome_lamp(15.3, 7.7, 8.85, "on", rng=4.5)                     # the landing by the balcony door
tube_light((13.85, 7.695, 12.0), 1.2, "z", 4601)              # the upstairs corridor
light_over("tube", [(13.85, 7.7, 12.0)], "on", rng=5.5)
desk_lamp(furniture_xf("motel", "TeacherDeskOffice"), -0.35, -0.3)   # the back office's desk lamp, still on
tube_light((16.9, 3.695, 15.2), 1.0, "x", 4602, dead=True)    # under the stair landing

# ---------------------------------------------------------------- the lobby
# The key board behind the desk, a rate card, a rack of leaflets, a wall clock, exit sign.
WEi = WF("z", X1 - T, -1)
WEi.box("KeyBoard", 4.6, 5.9, 1.2, 2.0, 0.0, 0.03, "city_oak")
r = rnd(4701)
for row in range(2):
    for col in range(6):
        a, y = 4.75 + col * 0.2, 1.8 - row * 0.35
        WEi.tube("KeyHook", (a, y, 0.03), (a, y + 0.02, 0.06), 0.006, "steel", sides=4)
        if r.random() < 0.55:
            WEi.box("Key", a - 0.012, a + 0.012, y - 0.1, y, 0.04, 0.046, "key")
            WEi.box("KeyTag", a - 0.03, a + 0.03, y - 0.2, y - 0.1, 0.045, 0.051, r.choice(("sign_red", "rail", "paper")))
clock(WEi, 6.4, 2.3, r=0.2)
WOf = WF("x", 9.1, -1)  # the office wall, lobby side
WOf.box("RateCard", 15.1, 15.9, 1.7, 2.4, 0.0, 0.02, "paper")
WOf.box("RateCardFrame", 15.06, 15.94, 2.4, 2.44, 0.0, 0.03, "city_oak")
WF_F.inner(T).box("ExitSign", 14.2, 14.8, 2.62, 2.84, 0.0, 0.08, "exit")
for p in range(8):
    px, pz, yaw = r.uniform(13.6, 17.2), r.uniform(0.8, 8.6), r.uniform(0, 180)
    if clear_of(SPOTS, px, 0.0, pz):
        obox("Paper", (px, 0.023, pz), (0.11, 0.002, 0.15), "paper", yaw=yaw)

# ---------------------------------------------------------------- the rooms
# Each room: curtains at the court window, a picture over the bed, a TV on a wall shelf (some
# gone, the bracket left), a wall mirror, litter.
def curtains(W, a0, a1, y0, y1, mk, torn=False):
    W.box("CurtainRod", a0 - 0.3, a1 + 0.3, y1 + 0.3, y1 + 0.33, 0.1, 0.13, "brassy")
    W.box("Curtain", a0 - 0.3, a0 - 0.05, y0 - 0.3 + (0.5 if torn else 0.0), y1 + 0.3, 0.11, 0.14, mk)
    if not torn:
        W.box("Curtain", a1 + 0.05, a1 + 0.3, y0 - 0.3, y1 + 0.3, 0.11, 0.14, mk)


WCi = WF("x", CZ + T, 1)  # the court wall, inside
for f in range(2):
    y0 = 4.0 * f
    for k, (x0, x1) in enumerate(ROOMS):
        rr = rnd(4800 + 10 * f + k)
        wx = x0 + (3.2 - 0.3) if k == 0 else (7.5 if k == 1 else 11.8)
        if not (f == 0 and k == 1):
            curtains(WCi, wx - WIN_W, wx + WIN_W, y0 + 1.0, y0 + 2.4, "curtain_a" if (f + k) % 2 else "curtain_b", torn=(f, k) in ((1, 0), (1, 1)))
        Wp = WF("z", (x1 if k < 2 else WX), -1)  # the room's east wall
        if (f, k) not in ((0, 1),):
            Wp.box("PictureFrame", 13.9, 14.7, y0 + 1.5, y0 + 2.1, 0.0, 0.03, "city_oak")
            Wp.box("Picture", 13.95, 14.65, y0 + 1.55, y0 + 2.05, 0.03, 0.036, rr.choice(("poster1", "poster2", "poster3")))
        Ww = WF("z", x0, 1)  # the room's west wall: the TV shelf and a mirror
        if (f, k) not in ((0, 0), (1, 0), (0, 2)):  # 101/201: the slide hole and torn corner; 103: the link door
            Ww.box("TVShelf", 12.0, 12.9, y0 + 1.25, y0 + 1.3, 0.0, 0.42, "city_oak")
            Ww.box("TVBracket", 12.4, 12.5, y0 + 1.0, y0 + 1.25, 0.0, 0.3, "steel_dk")
            if rr.random() < 0.6:
                rbox("TV", *sorted((Ww.P(12.1, 0, 0.04)[0], Ww.P(12.8, 0, 0.4)[0])), y0 + 1.3, y0 + 1.82, 12.1, 12.8, 0.04, "tv")
        for p in range(5):
            px, pz, yaw = rr.uniform(x0 + 0.4, x1 - 0.4), rr.uniform(10.8, 15.6), rr.uniform(0, 180)
            in_cave = k == 1 and 4.9 < px < 8.1 and 11.3 < pz < 14.9
            in_corner = (f, k) == (1, 0) and pz > 13.0
            if clear_of(SPOTS, px, y0, pz) and not in_cave and not in_corner:
                obox("Paper", (px, y0 + (0.023 if y0 == 0.0 else 0.008), pz), (0.11, 0.002, 0.15), "paper", yaw=yaw)

# ---------------------------------------------------------------- pipes, vines, weeds, grime
downpipe(WF_B, 4.3, TOP - 0.55)
downpipe(WF_B, 13.3, TOP - 0.55)
downpipe(WF_E, 9.6, TOP - 0.55)
# no downpipe on the wing's front: the sign's arrow hangs there
vine(WF_B, 8.2, 0.1, 5.0, 4901, spread=0.5)
vine(WF_E, 15.0, 0.1, 6.0, 4902, spread=0.8)
vine(WF_W, 10.6, 0.1, 3.5, 4903, spread=0.3, leaves=2)
for (W, a0, a1, s) in ((WF_B, 0.0, 9.0, 4911), (WF_B, 12.6, X1, 4912), (WF_E, 0.0, Z1, 4913), (WF_F, 15.4, X1, 4914), (WF_W, 14.2, Z1, 4915)):
    weeds_along(W, a0, a1, s)
r = rnd(4921)
for (W, a0, a1) in ((WF_F, WX, X1), (WF_B, 3.8, X1), (WF_E, 0.0, Z1), (WF_C, 0.0, WX), (WF_V, 0.0, CZ)):
    a = a0 + 0.4
    while a < a1 - 0.8:
        w = r.uniform(0.3, 0.9)
        # on the court walls a streak hugs the wall: the balcony brings it within reach
        streak(W, a, a + w, TOP - 0.55 - r.uniform(1.0, 2.4), TOP - 0.86, 0.018 if W in (WF_C, WF_V) else 0.06)
        a += w + r.uniform(0.8, 2.4)

# ---------------------------------------------------------------- the roof
# Low clutter only: vents, drains, a pipe run on sleepers, puddles, a fallen aerial.
for (x, z) in ((2.0, 11.2), (9.4, 12.0), (11.6, 15.2), (16.6, 2.2), (14.0, 5.6)):
    tube("Vent", (x, 8.0, z), (x, 8.3, z), 0.08, "steel", 8)
    obox("VentCap", (x, 8.34, z), (0.16, 0.04, 0.16), "steel", yaw=22)
for (x, z) in ((0.8, 10.8), (12.3, 15.6), (17.2, 0.8), (17.2, 15.6)):
    box("Drain", x - 0.15, x + 0.15, 8.0, 8.02, z - 0.15, z + 0.15, "steel_dk", collide=False)
for x in (9.0, 10.5, 12.0):
    box("Sleeper", x - 0.1, x + 0.1, 8.0, 8.08, 13.3, 13.7, "city_wood_dark", collide=False)
tube("RoofPipe", (8.6, 8.15, 13.5), (12.6, 8.15, 13.5), 0.07, "pipe", 8)
for (x0, x1, z0, z1) in ((9.2, 11.4, 10.9, 12.0), (15.0, 17.0, 6.6, 8.0)):
    box("Puddle", x0, x1, 8.008, 8.01, z0, z1, "city_grime", collide=False)
tube("Aerial", (14.2, 8.05, 2.0), (16.4, 8.12, 3.1), 0.02, "steel", 5)
for k in range(4):
    t = 0.2 + 0.2 * k
    cx, cz = 14.2 + 2.2 * t, 2.0 + 1.1 * t
    tube("AerialRod", (cx - 0.2, 8.07, cz + 0.4), (cx + 0.2, 8.07, cz - 0.4), 0.008, "steel", 4)
