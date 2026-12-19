# STARLITE MOTEL, detail pass. Run from motel.py after the collision pieces exist
# (start(..., detail=True)): this file paints the visible shells and places the hand-shaped parts
# of hand_py/motel.py (outside) and hand_py/motel_inside.py, and the solid rubble. Godot world
# coordinates (lib.py). Names used from motel.py: T, X1, Z1, WX, CZ, TOP, ROOMS, PARTS, LA, LB, S0,
# S1, HATCH, BALC, RAIL_GAP, POSTS, the openings and WIN_* tables.
for _f in ("bldkit", "laundromat", "motel", "motel_inside"):      # the laundromat's file holds the general wall tools
    exec(open(ROOT + "assets/source/buildings/hand_py/%s.py" % _f, encoding="utf-8").read())


# ---------------------------------------------------------------- shells: cut, then paint
def _indoors(p):
    if p.y > 8.0:
        return False
    in_bar = T < p.x < WX + T and CZ + T < p.z < Z1 - T
    in_wing = WX + T < p.x < X1 - T and T < p.z < Z1 - T
    return in_bar or in_wing


def _reveal(c, n):
    """The faces through a wall's thickness: painted jambs in the doorways, brick where it blew out."""
    if abs(n.y) > 0.5 and not n.y < -0.9:
        return None
    for ((a, b, y0, y1), along, z0, mk) in ([(DOOR_LOBBY, "x", 0.0, "m_cr"), (DOOR_COURT, "z", WX, "m_cr"), (DOOR_BALC, "z", WX, "m_cr"), (LINK, "z", PARTS[1], "m_wdk"), (OFFICE_DOOR, "x", 9.1, "m_cr"), (DOOR_205, "x", 8.0, "m_wdk")]
                                            + [((p, q, 4.0 * f, 4.0 * f + 2.3), "x", CZ, "m_cr") for ((f, _k), (p, q)) in ROOM_DOORS.items()]):
        u, v, m = (c.x, c.z, n.x) if along == "x" else (c.z, c.x, n.z)
        if z0 - 0.02 < v < z0 + T + 0.02 and y0 - 0.1 < c.y < y1 + 0.1 and (abs(m) > 0.9 and min(abs(u - a), abs(u - b)) < 0.1 or n.y < -0.9 and a < u < b):
            return mk
    return None


def _rule(shell, base, c, n):
    if c.y > 8.02 and 0.2 < n.y < 0.98:
        return None  # the coping lies over the pent wall tops
    if shell == "ramp" or base in ("WallRail", "Post"):
        return None  # visible steps, railings and steel posts replace them
    if n.y < -0.9 and c.y < 0.01:
        return None
    if base == "FloorBalcony":
        return "city_concrete"
    if shell in ("wall", "inner"):     # what shows where the finish is gone
        if n.y > 0.9:
            return "city_concrete"
        rev = _reveal(c, n)
        if rev:
            return rev
        if c.y > 8.0:
            return "city_concrete"
        return "city_plaster" if shell == "inner" or _indoors(c + n * 0.05) else "city_brick"
    if shell in ("floor", "roof"):
        if n.y > 0.9:
            return "city_roof_tar" if shell == "roof" else "city_wood"
        return "city_plaster" if n.y < -0.9 else "city_concrete"
    return "city_concrete"


cut_levels([o for o in shells() if o["shell"] in ("wall", "inner")], (4.0, 8.0))
paint_shells(_rule)
settle_shells()
SPOTS = furniture_spots("motel")
WF_F = WF("x", 0.0, -1)     # the wing's street front
WF_B = WF("x", Z1, 1)       # the back
WF_C = WF("x", CZ, -1)      # the bar's court wall
WF_E = WF("z", X1, 1)       # the wing's east side
WF_V = WF("z", WX, -1)      # the wing's court wall
WF_W = WF("z", 0.0, -1)     # the bar's west end


def _slots(side, floors=(0, 1)):
    return [(c - WIN_W, c + WIN_W, 4 * f + 1.0, 4 * f + 2.4) for (s, f, c) in WIN_SLOTS if s == side and f in floors]


def _grow(rects, m):
    return [(a - m, b + m, c - m, d + m) for (a, b, c, d) in rects]


def _in(side, floors=(0, 1)):      # a window's hole in the finish of the wall inside
    return [(a0 - 0.064, a1 + 0.064, y0 - 0.044, y1 + 0.064) for (a0, a1, y0, y1) in _slots(side, floors)]


def _door(q):
    return (q[0] - 0.142, q[1] + 0.142, q[2] - 0.1, q[3] + 0.15)


# ---------------------------------------------------------------- windows and doors
for i, (ax, face, out, a0, a1, y0, y1) in enumerate(S["boarded"]):
    window_boarded(WF(ax, face, out), a0, a1, y0, y1, T, 4200 + i, lit=(i in (2, 7)), inside=True, max_half=0.83)      # short of the shutters
i = 0
for (W, opens) in ((WF_B, S_OPEN), (WF_C, C_OPEN), (WF_E, E_OPEN), (WF_V, V_OPEN), (WF_W, W_OPEN), (WF_F, [WIN_LOBBY])):
    for (a0, a1, y0, y1) in opens:
        window_open(W, a0, a1, y0, y1, T, 4300 + i if W is not WF_F else 4390)
        lining(W, a0, a1, y0, y1, "m_cr")
        for (u, v, p, q) in ((a0 - 0.075, a0 - 0.002, y0, y1), (a1 + 0.002, a1 + 0.075, y0, y1)):
            W.box("OpenFrame", u, v, p + 0.012, q - 0.009, 0.0, 0.022, "m_cr")
        inner_casing(W.inner(T), a0, a1, y0, y1, "m_cr")
        i += 1
# No wall air conditioners here: on the back and the east side each one stood over a spawn.
for (W, side) in ((WF_B, "S"), (WF_E, "E"), (WF_V, "V"), (WF_W, "W")):
    for q in _slots(side):
        shutters(W, *q, int(q[0] * 10 + q[2] + W.plane * 3))

court_doors_r = [(a, b, 4.0 * f, 4.0 * f + 2.3) for ((f, k), (a, b)) in ROOM_DOORS.items()]
doorway(WF_F, DOOR_LOBBY[0], DOOR_LOBBY[1], 2.4, T, mk="m_cr", step=0.0, state="empty")
doorway(WF_V, DOOR_COURT[0], DOOR_COURT[1], 2.3, T, mk="m_cr", step=0.5, state="working", paint="paintwood_green")
doorway(WF_V, DOOR_BALC[0], DOOR_BALC[1], 2.3, T, mk="m_cr", y=4.0, state="empty")
DOOR_STATE = {(0, 0): "working", (0, 2): "working", (1, 0): "empty", (1, 1): "working", (1, 2): "broken"}
for ((f, k), (a, b)) in ROOM_DOORS.items():
    doorway(WF_C, a, b, 2.3, T, mk="m_cr", y=4.0 * f, state=DOOR_STATE[(f, k)], paint="paintwood_green")
    door_boards(WF_C, a, b, 2.3, 4.0 * f)
    door_boards(WF_C.inner(T), a, b, 2.3, 4.0 * f)
    room_number(WF_C, a - 0.34, 4.0 * f + 1.72, "%d0%d" % (f + 1, k + 1), k)
    live = (f, k) in ((0, 0), (1, 1), (1, 2))       # motel.tscn lights the live ones
    door_lamp(WF_C, (a + b) / 2, 4.0 * f + 2.67, live)
deco_door(None, 1.2, 2.3 - DOOR_HEAD_GAP, "doorpaint_green", yaw=20, pitch=90, damage=4, centre=(9.9, 4.115, 11.6))  # 203's door, kicked in flat
doorway(WF("z", PARTS[1], -1), LINK[0], LINK[1], 2.3, T, mk="m_wdk", state="empty")
doorway(WF("x", 9.1, -1), OFFICE_DOOR[0], OFFICE_DOOR[1], 2.3, T, mk="m_cr", state="empty")
doorway(WF("x", 8.3, 1), DOOR_205[0], DOOR_205[1], 2.3, T, mk="m_wdk", y=4.0, state="working", paint="paintwood_green")
door_boards(WF_F, DOOR_LOBBY[0], DOOR_LOBBY[1], 2.4, d=0.062)
door_boards(WF_F.inner(T), DOOR_LOBBY[0], DOOR_LOBBY[1], 2.4)
for (q, y) in ((DOOR_COURT, 0.0), (DOOR_BALC, 4.0)):
    door_boards(WF_V, q[0], q[1], 2.3, y)
    door_boards(WF_V.inner(T), q[0], q[1], 2.3, y)
for W in (WF("z", PARTS[1], -1), WF("z", PARTS[1] + T, 1)):
    door_boards(W, LINK[0], LINK[1], 2.3, 0.0, "m_wdk", foot="m_wd")
for W in (WF("x", 9.1, -1), WF("x", 9.4, 1)):
    door_boards(W, OFFICE_DOOR[0], OFFICE_DOOR[1], 2.3)
for W in (WF("x", 8.0, -1), WF("x", 8.3, 1)):
    door_boards(W, DOOR_205[0], DOOR_205[1], 2.31, 4.0, "m_wdk", foot="m_wd")

# ---------------------------------------------------------------- the blown walls, the slide hole
RAG_C, RAG_B = ragged_rects(BLOWN_FRONT, 4501, ch=0.15, top_rows=(2, 3)), ragged_rects(BLOWN_BACK, 4505, ch=0.15, top_rows=(2, 3))
RAG_CI, RAG_BI = ragged_rects(BLOWN_FRONT, 4503, ch=0.15, ext=(0.1, 0.36), top_rows=(2, 3)), ragged_rects(BLOWN_BACK, 4507, ch=0.15, top_rows=(2, 3))
ragged_breach(WF_C, RAG_C, 4502, "brick", "m_pk")
ragged_breach(WF_C.inner(T), RAG_CI, 4504, "brick", "m_tq2")
ragged_breach(WF_B, RAG_B, 4506, "brick", "m_pk")
ragged_breach(WF_B.inner(T), RAG_BI, 4508, "brick", "m_cr")
for (W, H_) in ((WF_C, BLOWN_FRONT), (WF_B, BLOWN_BACK)):
    for _q in H_:
        glass_record(W, *_q, T, "hole")   # openings_check: a real hole, open in collision too
_lip = lambda holes, rag: list(holes) + [(a - 0.056, b + 0.056, c - 0.006, d + 0.006) for (a, b, c, d, _l, _r) in rag]
HC, HB, HCI, HBI = _lip(BLOWN_FRONT, RAG_C), _lip(BLOWN_BACK, RAG_B), _lip(BLOWN_FRONT, RAG_CI), _lip(BLOWN_BACK, RAG_BI)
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
        W.obox("BrokenBrick", a, y, 0.028 + 0.0065 * (k % 9) + (0.0085 if k % 9 > 2 else 0.0), r.uniform(0.07, 0.12), r.uniform(0.03, 0.045), 0.02, r.choice(("brick", "brick_dk")), tilt=r.uniform(-18, 18))
SLIDE = _grow([SLIDE_HOLE], 0.07)

# ---------------------------------------------------------------- the six sides
_th = lambda s: [trim_hole(*q) for q in _slots(s)]
facade(WF_F, WX, X1, [door_hole(DOOR_LOBBY), trim_hole(*WIN_LOBBY)], [], 67, stone=True)
facade(WF_B, 0.0, X1, _th("S") + _grow(CORNER_S, 0.03), HB + SLIDE[:0], 62, torn=(0, CORNER_S[1][1] + 0.02),
       spots=((17.35, 3.6, 0.62, 1.05), (8.7, 4.6, 0.75, 0.42), (13.85, 7.25, 0.5, 0.42), (3.75, 3.5, 0.5, 0.75), (8.45, 1.55, 0.35, 0.45), (5.0, 7.3, 0.5, 0.3), (12.3, 4.4, 0.4, 0.5)),
       cracks=([(5.9, 7.6), (5.75, 7.3), (5.95, 7.0), (5.8, 6.7), (5.86, 6.58)], [(16.1, 4.9), (16.3, 4.5), (16.2, 4.1), (16.45, 3.7), (16.4, 3.3)], [(4.55, 5.6), (4.75, 5.1), (4.65, 4.7), (4.9, 4.2)]))
facade(WF_C, 0.0, WX, [door_hole(q) for q in court_doors_r] + _th("C"), HC, 63, m=(1, -1),
       spots=((4.45, 6.95, 0.6, 0.5), (8.85, 7.05, 0.7, 0.45), (12.65, 3.0, 0.3, 0.45), (0.3, 7.2, 0.3, 0.45)), cracks=([(2.3, 7.5), (2.5, 7.2), (2.35, 6.9), (2.45, 6.65)], [(12.75, 6.9), (12.6, 6.5), (12.72, 6.1), (12.6, 5.7)]))
facade(WF_E, 0.0, Z1, _th("E"), [], 64, spots=((0.7, 4.1, 0.6, 1.0), (11.0, 2.2, 1.0, 0.85), (15.6, 6.9, 0.75, 0.7), (5.25, 3.7, 0.6, 0.42), (14.2, 1.35, 0.7, 0.4), (8.75, 4.4, 0.36, 0.6)),
       cracks=([(8.6, 7.5), (8.75, 7.0), (8.6, 6.6), (8.85, 6.0), (8.75, 5.5), (8.95, 4.9)], [(11.6, 4.6), (11.75, 4.1), (11.6, 3.7), (11.8, 3.2)]))
facade(WF_V, 0.0, CZ, [door_hole(DOOR_COURT), door_hole(DOOR_BALC)] + _th("V"), [], 65, m=(1, -1),
       spots=((0.6, 3.7, 0.55, 0.85), (7.3, 3.3, 0.5, 0.34), (4.1, 7.35, 0.6, 0.32), (4.3, 3.2, 0.5, 0.3)), cracks=([(7.7, 7.6), (7.85, 7.2), (7.7, 6.8), (7.95, 6.4)], [(3.9, 5.6), (4.1, 5.2), (3.95, 4.8), (4.1, 4.3)]))
facade(WF_W, CZ, Z1, SLIDE + _th("W") + _grow(CORNER_W, 0.03), [], 66, torn=(1, CORNER_W[1][0] - 0.02), spots=((12.2, 2.6, 0.75, 0.7), (15.6, 3.5, 0.6, 1.0), (10.35, 4.3, 0.36, 0.6)),
       cracks=([(13.2, 5.9), (13.35, 5.3), (13.2, 4.8), (13.4, 4.2), (13.3, 3.6)],))
for (W, a, y, R, sd) in ((WF_V, 4.1, 6.55, 0.5, 1), (WF_E, 10.45, 6.2, 0.52, 2), (WF_E, 5.25, 6.75, 0.36, 3), (WF_B, 12.55, 6.35, 0.5, 4), (WF_W, 10.5, 3.2, 0.36, 5)):
    starburst(W, a, y, R, sd)
entrance()
balcony()
spout(WF_B, 4.3, TOP - 0.85)
spout(WF_B, 13.3, TOP - 0.85)
spout(WF_E, 9.6, TOP - 0.85)
ivy(WF_B, 8.15, 0.0, 5.0, 4901, d=0.05)
ivy(WF_E, 15.0, 0.0, 6.0, 4902, spread=0.7, d=0.066)
ivy(WF_W, 10.6, 0.0, 3.0, 4903, spread=0.3, d=0.05)
r = rnd(4961)
for (W, a0, a1) in ((WF_B, 0.1, 9.0), (WF_B, 12.6, X1), (WF_E, 0.1, Z1), (WF_F, 15.6, X1), (WF_W, 10.1, 14.4), (WF_W, 15.9, Z1), (WF_V, 0.2, 3.8)):
    a = a0 + r.uniform(0.0, 0.4)
    while a < a1:
        K.weeds(W.P(a, 0.0, r.uniform(0.08, 0.15)), r.randint(2, 4), r.uniform(0.18, 0.4), r.randint(0, 9999), r=0.06)
        a += r.uniform(0.9, 2.4)

# ---------------------------------------------------------------- room 201's torn corner
for (W, steps) in ((WF_B, CORNER_S), (WF_W, CORNER_W)):
    for (a0, a1, y0, _y1) in steps:
        brick_edge(W, max(a0, 0.02), min(a1, Z1 - T if W is WF_W else a1), y0, 4551 + int(a0 * 7))
torn_floor(*CORNER, 8.0, 4556, sides="ne", tar=True)
with K.sub((1.93, 7.81, CORNER[2] + 0.02), yaw=180, pitch=-52):      # a slab of roof still hanging by its felt
    K.slab("HangRoof", [(-0.6, -0.02), (0.62, -0.02), (0.5, -0.5), (0.2, -0.72), (-0.1, -0.6), (-0.45, -0.66)], lambda u, v, w: (u, w, v), 0.03, 0.055, "m_gm")
    for k in range(5):
        K.rb("HangRoof", -0.55 + k * 0.225, -0.34 + k * 0.225, 0.0, 0.033, -0.4 - 0.06 * (k % 3), 0.0, 0.006, "m_wlt" if k % 2 else "m_wd")
rubble((1.7, 4.0, 14.9), 1.0, 4552, n=11, h=0.3)
rubble((0.5, 0.0, Z1 + 0.9), 0.9, 4553, n=10, h=0.3)   # behind the corner, off the side street's pavement

# ---------------------------------------------------------------- room 202: the caved roof and floor
torn_floor(*CAVE_ROOF, 8.0, 4561, tar=True)
torn_floor(*CAVE_FLOOR, 4.0, 4562)
rubble((6.6, 0.0, 12.9), 1.2, 4563, n=15, h=0.34)
rubble((7.75, 4.0, 14.9), 0.6, 4564, n=7, h=0.25)
rubble((5.05, 4.0, 12.6), 0.5, 4565, n=6, h=0.22)   # clear of the door leaf's swing

# ---------------------------------------------------------------- the rooms
WCi, WBi, WWi = WF_C.inner(T), WF_B.inner(T), WF_W.inner(T)
_hC = lambda f: [_door(q) for q in court_doors_r if abs(q[2] - 4.0 * f) < 0.1] + _in("C", (f,)) + (HCI if f == 0 else [])
_hB = lambda f: _in("S", (f,)) + (HBI if f == 0 else _grow(CORNER_S, 0.04))
_hW = lambda f: (SLIDE if f == 0 else _in("W", (1,)) + _grow(CORNER_W, 0.04))
_link = [_door((LINK[0], LINK[1], 0.0, 2.3))]


def room_walls(f, k):
    """The four inside walls of a room: (face, from, to, holes)."""
    x0, x1 = ROOMS[k]
    ww = (WWi, _hW(f)) if k == 0 else (WF("z", x0, 1), _link if (f, k) == (0, 2) else [])
    we = (WF("z", x1, -1), _link if (f, k) == (0, 1) else [])
    return ((WCi, x0, x1, _hC(f)), (WBi, x0, x1, _hB(f)), (ww[0], CZ + T, Z1 - T, ww[1]), (we[0], CZ + T, Z1 - T, we[1]))


for f in range(2):
    for k in range(3):
        y, top, sd = 4.0 * f, 4.0 * f + 3.64, 100 * f + 10 * k
        x0, x1 = ROOMS[k]
        for n, (W, a0, a1, holes) in enumerate(room_walls(f, k)):
            if (f, k) == (0, 0):          # 101: walnut sheets under star paper
                paneling(W, a0, a1, y + 0.1, y + 1.02, holes, sd + n)
                paper(W, a0, a1, y + 1.05, top, holes, sd + n, "burst")
                foot_rail(W, a0, a1, y, holes, "m_wdk", y + 1.04)
            elif (f, k) == (0, 1):        # 102: slump block in two greens, bare round the blast
                slump(W, a0, a1, y + 0.016, top + 0.04, holes, sd + n, ("m_tq2", "m_tq", "m_cr", "m_s2"), split=y + 1.35)
            elif (f, k) == (0, 2):        # 103: pink and cream stripes over cream boards
                tiles("Bead", W, a0, a1, y + 0.1, y + 0.92, 0.14, 0.82, holes, lambda a, v, r: "m_cr" if r.random() < 0.88 else "m_s2", sd + n, w=0.014, b=0.006, g=0.002, chip=0.02)
                paper(W, a0, a1, y + 0.96, top, holes, sd + n, "stripe")
                foot_rail(W, a0, a1, y, holes, "m_cr", y + 0.95)
            elif (f, k) == (1, 0):        # 201: mustard with big discs, open to the weather
                cut = CORNER_W[1][0] - 0.04 if n == 2 else a1      # a seam at the torn edge
                paper(W, a0, cut, y + 0.1, top, holes, sd + n, "disc")
                if cut < a1:
                    paper(W, cut, CORNER_W[0][0] - 0.04, y + 0.1, top, holes, sd + n + 5, "disc")
                    paper(W, CORNER_W[0][0] - 0.04, a1, y + 0.1, top, holes, sd + n + 6, "disc")
                foot_rail(W, a0, a1, y, holes, "m_wd")
            elif (f, k) == (1, 1):        # 202: green board and batten
                tiles("Batten", W, a0, a1, y + 0.1, top, 0.32, top - y - 0.1, holes, lambda a, v, r: "m_gn" if r.random() < 0.85 else "m_tqd", sd + n, w=0.014, b=0.004, g=0.022, chip=0.0, gone=lost(W, sd + n, level=0.6))
                foot_rail(W, a0, a1, y, holes, "m_wdk", y + 1.1)
            else:                         # 203: rust paper with leaves over walnut
                paneling(W, a0, a1, y + 0.1, y + 0.9, holes, sd + n, ("m_wd", "m_ca"))
                paper(W, a0, a1, y + 0.94, top, holes, sd + n, "leaf")
                foot_rail(W, a0, a1, y, holes, "m_wdk", y + 0.92, 0.04 if n == 2 else 0.03)
            if (f, k) != (0, 1):
                rail(W, a0, a1, top + 0.02, holes, "m_wdk" if (f, k) in ((0, 0), (1, 1), (1, 2)) else "m_cr", "Cove", 0.045)
        cave = [(CAVE_FLOOR if f == 0 else CAVE_ROOF)] if k == 1 else ([CORNER] if (f, k) == (1, 0) else [])
        pads(x0, x1, CZ + T, Z1 - T, 4.0 * f + 3.7, _grow(cave, 0.14), 170 + sd, ("m_cr", "m_s2") if k != 1 else ("m_wh", "m_cr"))
        keys = {(0, 0): ("m_tqd", "m_tq"), (0, 1): ("m_de", "m_s1"), (0, 2): ("m_ma", "m_rd"), (1, 0): ("m_wd", "m_ca"), (1, 1): ("m_gn", "m_tqd"), (1, 2): ("m_rd", "m_bd")}[(f, k)]
        dr = ROOM_DOORS.get((f, k), (5.6, 7.0))
        carpet(x0, x1, CZ + T, Z1 - T, y, 0.015 if f == 0 else 0.008, keys[0], keys[1], 190 + sd, _grow([CAVE_FLOOR], 0.05) if (f, k) == (1, 1) else [], worn=(((dr[0] + dr[1]) / 2, CZ + 0.8), ((dr[0] + dr[1]) / 2 + 0.2, CZ + 2.0)))
        if (f, k) != (0, 1):
            wx = (3.2, 7.5, 11.8)[k]
            rod = (max(x0 + 0.08, wx - WIN_W - 0.32), min(x1 - 0.08, wx + WIN_W + 0.32))
            if (f, k) in ((0, 0), (1, 0)):
                rod = (2.45, 4.05)
            if k == 1:
                rod = (6.45, 8.36)
            if k == 2:
                rod = (10.78, 12.8)
            curtains(WCi, wx - WIN_W, wx + WIN_W, y + 1.0, y + 2.4, {0: "m_or", 1: "m_cr", 2: "m_tq"}[(k + f) % 3], sd, torn=(f, k) in ((1, 0), (1, 1)), rod=rod)

for (f, k, st) in ((0, 0, "on"), (0, 1, "flicker"), (0, 2, "on"), (1, 0, "flicker"), (1, 2, "blink")):      # 202 has only its sky
    saucer((ROOMS[k][0] + ROOMS[k][1]) / 2, 4.0 * f + 3.69, 14.9 if (f, k) == (0, 1) else 12.9, st, mk={0: "m_tq", 1: "m_or", 2: "m_rd"}[(f + k) % 3])
_E = lambda k: WF("z", ROOMS[k][1], -1)
_W = lambda k: WF("z", ROOMS[k][0], 1)
scene(_E(0), 14.2, 1.95, 0.8, 0.6, "desert", -4)
scene(_E(2), 12.6, 1.95, 0.8, 0.6, "pool", 3)
scene(_E(0), 12.0, 5.85, 0.8, 0.6, "pool", 5)
scene(_W(1), 15.2, 5.95, 0.7, 0.55, "boot", -8)
scene(_E(2), 13.45, 5.95, 0.8, 0.6, "desert", 2)
tv(_W(1), 12.45, 2.06, 1, "smashed")
tv(_W(1), 11.55, 6.06, 2, "gone")
tv(_W(2), 12.45, 6.06, 3)
tv(_W(2), 14.6, 2.06, 4)
for (W, a, y) in ((_E(0), 15.35, 1.35), (_E(2), 13.75, 1.35), (_E(0), 13.15, 5.35), (_E(2), 11.15, 5.35)):
    sconce(W, a, y, "m_or" if y > 4 else "m_tq")
coin_box(_E(0), 13.05, 0.95)
coin_box(_E(2), 11.4, 0.95)
coin_box(_E(2), 15.75, 4.95)
mirror(WWi, 11.9, 1.6)
mirror(_W(2), 11.2, 1.6)
mirror(_W(2), 11.2, 5.6)
coat_rail(WBi, 1.0, 1.75)
coat_rail(WBi, 9.42, 5.75)

# ---------------------------------------------------------------- the lobby
WFi, WEi, WVi = WF_F.inner(T), WF_E.inner(T), WF_V.inner(T)
WOf, WOb = WF("x", 9.1, -1), WF("x", 9.4, 1)       # the office wall, lobby side and back
XA, XB = WX + T, X1 - T
box("FloorPlate", XA, XB, 0.0, 0.008, T, 9.1, "m_gm", collide=False)
lino(XA, XB, T, 9.1, 4711, star=(15.1, 4.8, 0.72))
fieldstone(WEi, T, 9.1, 0.02, 3.68, _in("E", (0,)), 71, 0.34, rise=0.022)
_lh = [_door(DOOR_LOBBY), (WIN_LOBBY[0] - 0.064, WIN_LOBBY[1] + 0.064, WIN_LOBBY[2] - 0.044, WIN_LOBBY[3] + 0.064)]
for n, (W, a0, a1, holes) in enumerate(((WFi, XA, XB, _lh), (WVi, T, 9.1, [_door(DOOR_COURT)] + _in("V", (0,))), (WOf, XA, LA[0], [_door(OFFICE_DOOR)]))):
    tiles("LobbyBoard", W, a0, a1, 0.12, 1.2, 0.24, 1.08, holes, lambda a, y, r: "m_tq" if r.random() < 0.88 else "m_tqd", 80 + n, w=0.016, b=0.006, g=0.004, chip=0.0)
    tiles("LobbyPanel", W, a0, a1, 1.25, 3.62, 1.15, 2.37, holes, lambda a, y, r: "m_cr", 84 + n, w=0.012, b=0.004, g=0.006, chip=0.0)
    foot_rail(W, a0, a1, 0.018, holes, "m_wdk", 1.225, 0.05)
    rail(W, a0, a1, 3.65, holes, "m_wdk", "Cove", 0.045)
pads(XA, XB, T, 9.1, 3.7, [], 88, ("m_wh", "m_cr"), 0.62)
pads(LA[0], XB, 9.1, S0, 3.7, [], 89, ("m_wh", "m_cr"), 0.4)
key_board(5.25, 1.75)
sunburst_clock(WEi, 5.25, 2.85)
rate_board(WOf, 15.5, 2.5)
scene(WVi, 6.9, 1.95, 1.0, 0.7, "desert", 0)
exit_box(WFi, 14.5, 2.78)
sputnik(15.4, 3.69, 4.6)

# ---------------------------------------------------------------- the back office, the stair, the landing
box("FloorPlate", XA, LA[0], 0.0, 0.015, 9.4, Z1 - T, "city_lino", collide=False)
box("FloorPlate", LA[0], XB, 0.0, 0.015, 9.1, S0, "city_lino", collide=False)
box("FloorPlate", LA[0], XB, 0.0, 0.015, S1, Z1 - T, "city_lino", collide=False)
_up = [(S0 + 0.25 * k, S0 + 0.25 * (k + 1), 0.0, 0.2 * k) for k in range(21)]       # behind the steps
green = ("m_sg", "m_s2", "m_cr", "m_s2")
slump(WF("z", XA, 1), 9.4, Z1 - T, 0.016, 3.68, [], 91, green, split=1.35)
slump(WOb, XA, SW0, 0.016, 3.68, [_door(OFFICE_DOOR)], 92, green, split=1.35)
slump(WBi, XA, XB, 0.016, 3.68, _in("S", (0,)), 93, green, split=1.35)
slump(WEi, 9.1, Z1 - T, 0.016, 3.98, _up, 94, green, split=1.35)
pads(XA, SW0, 9.4, Z1 - T, 3.7, [], 95, ("m_wh", "m_s2"), 0.6)
pads(SW0, XB, S1, Z1 - T, 3.7, [], 96, ("m_wh", "m_s2"), 0.4)
WSo, WSs, WSe = WF("z", SW0, -1), WF("z", LA[0], 1), WF("x", S1, 1)    # the stair wall: office side, stair side, end
slump(WSo, 9.4, S1 - 0.03, 0.016, 3.68, [], 97, green, split=1.35)
slump(WSs, 9.13, S1, 0.016, 3.98, _up, 98, green, split=1.35)
slump(WSe, SW0 + 0.03, XB, 0.016, 3.68, [], 99, green, split=1.35)
K.rb("CornerPost", SW0 - 0.026, SW0 + 0.03, 0.0, 3.686, S1 - 0.03, S1 + 0.026, 0.008, "m_wdk")
K.rb("CornerPost", LA[0] - 0.03, LA[0] + 0.026, 0.0, 3.686, 9.074, 9.13, 0.008, "m_wdk")
coat_rail(WSo, 10.6, 1.75)
scene(WSs, 10.7, 2.5, 0.9, 0.65, "desert", 4, d=0.029)
flight(LA[0], LA[1], S0, S1, 0.0, 4.0, "m_tqd", ("m_wd", "m_ca"), "m_br")
flight(LB[0], LB[1], S1, S0, 4.0, 8.0, "m_tqd", ("m_wd", "m_ca"), "m_br")
stair_rails()
for _k, _x in enumerate((LB[0] + 0.08, LB[1] - 0.09)):
    stair_guard(_x, S1, S0, 4.0, "m_tqd", "m_tqd", "m_wdk", "m_br", "m_ye", 811 + _k)
for (W, s0, s1, y0, y1) in ((WEi, S0, S1, 0.0, 4.0), (WSs, S0, S1, 0.0, 4.0)):
    wood(stair_skirt(W, s0, s1, y0, y1, "m_wdk"), "m_wdk", int(s0) + int(W.plane), 0.3, "z")
peg_board(WF("z", XA, 1), 12.0, 1.95, 1.2, 0.8)
desk_lamp(furniture_xf("motel", "TeacherDeskOffice"), -0.35, -0.3)   # the back office's desk lamp, still on
saucer(14.6, 3.69, 12.6, "flicker", mk="m_cr")
tube_fitting(16.9, 3.692, 15.2, 1.0, "x", dead=True)          # under the stair landing
upst = ("m_tq2", "m_tq", "m_cr", "m_s2")
_low = [(S0 + 0.25 * k, S0 + 0.25 * (k + 1), 4.0, 8.0 - 0.2 * k) for k in range(0)]
slump(WF("z", XA, 1), 8.3, Z1 - T, 4.1, 7.68, [_door(DOOR_BALC)], 101, upst, split=5.2)
slump(WF("x", 8.3, 1), XA, XB, 4.1, 7.68, [_door(DOOR_205)], 102, upst, split=5.2)
slump(WBi, XA, XB, 4.1, 7.68, _in("S", (1,)), 103, upst, split=5.2)
slump(WEi, 8.3, Z1 - T, 4.1, 7.68, _in("E", (1,)), 104, upst, split=5.2)
for (W, a0, a1, holes) in ((WF("z", XA, 1), 8.3, Z1 - T, [_door(DOOR_BALC)]), (WF("x", 8.3, 1), XA, XB, [_door(DOOR_205)]), (WBi, XA, XB, []), (WEi, 8.3, S0, [])):
    skirt(W, a0, a1, 4.001, holes, "m_wdk", 0.1, 0.026)
pads(XA, XB, 8.3, Z1 - T, 7.7, _grow([HATCH], 0.02), 105, ("m_wh", "m_cr"), 0.6)
carpet(XA, LB[0] - 0.0, 8.3, Z1 - T, 4.0, 0.008, "m_wd", "m_ca", 106, worn=((13.9, 9.1), (13.9, 13.0)))
saucer(15.3, 7.69, 8.85, "on", rng=4.5, mk="m_tq")
tube_fitting(13.85, 7.692, 12.0, 1.2, "z")
light_over("tube", [(13.85, 7.7, 12.0)], "on", rng=5.5, drop=0.1)

# ---------------------------------------------------------------- 205, the cowboy suite
for n, (W, a0, a1, holes) in enumerate(((WFi, XA, XB, []), (WEi, T, 8.0, _in("E", (1,))), (WVi, T, 8.0, _in("V", (1,))), (WF("x", 8.0, -1), XA, XB, [_door(DOOR_205)]))):
    logs(W, a0, a1, 4.1, 7.64, holes, 111 + n)
    skirt(W, a0, a1, 4.001, holes, "m_wdk", 0.1, 0.027)
tiles("CeilPlank", Ceiling(7.7), XA, XB, T, 8.0, 2.2, 0.2, [], lambda a, y, r: r.choice(("m_wd", "m_wd", "m_ca")), 116, w=0.016, b=0.006, g=0.005, chip=0.0, gone=lost(Ceiling(7.7), 116, level=0.62, k=0.9))
for z in (1.7, 4.15, 6.6):
    K.rb("CeilBeam", XA - 0.001, XB + 0.001, 7.52, 7.705, z - 0.08, z + 0.08, 0.014, "m_wdk")
carpet(XA, XB, T, 8.0, 4.0, 0.015, "m_bd", "m_ca", 117, worn=((14.0, 7.2), (14.6, 5.8)))
wagon_wheel(WF_E.inner(T), 1.35, 5.75)
scene(WEi, 5.3, 6.35, 0.9, 0.65, "boot", 0, d=0.06)
scene(WFi, 16.7, 5.85, 0.9, 0.65, "desert", -3, d=0.06)
saucer(15.4, 7.69, 4.2, "on", mk="m_rd")
rug(14.4, 15.9, 5.9, 6.9, 4.015, ("m_ma", "m_ca", "m_cr"), 4)
trash()

# ---------------------------------------------------------------- the roof
roof_things()
for (x0, x1, z0, z1) in ((9.2, 11.4, 10.95, 11.7), (15.0, 17.0, 7.1, 7.9)):
    box("Puddle", x0, x1, 8.002, 8.0165, z0, z1, "city_grime", collide=False)
_f = lambda W, a0, a1, y0=0.0, y1=8.6: (W, a0, a1, y0, y1)
cull_hidden([_f(q, *e) for (W, e) in ((WF_F, (WX, X1)), (WF_B, (0.0, X1)), (WF_C, (0.0, WX)), (WF_E, (0.0, Z1)), (WF_V, (0.0, CZ)), (WF_W, (CZ, Z1))) for q in (W, W.inner(T))]
            + [_f(WF("z", PARTS[k] + e * T, 1 if e else -1), CZ, Z1) for k in (0, 1) for e in (0, 1)] + [_f(WF("z", WX, -1), CZ, Z1), _f(WF("z", XA, 1), CZ, Z1), _f(WOf, WX, X1), _f(WOb, WX, X1), _f(WSo, 9.4, S1), _f(WSs, 9.1, S1), _f(WSe, SW0, XB), _f(WF("x", 8.0, -1), WX, X1), _f(WF("x", 8.3, 1), WX, X1)], (0.0, 4.0, 8.0))
