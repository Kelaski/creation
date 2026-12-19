# ENGINE CO. 9, detail pass. Run from fire_station.py after the collision pieces exist
# (start(..., detail=True)): this file paints the visible shells and places the hand-shaped parts of
# hand_py/fire_station.py (outside) and hand_py/fire_station_inside.py, the rubble and the solid
# wrecked engine. Godot world coordinates (lib.py). Names used from fire_station.py: T, X1, Z1, TOP,
# TW, TOWER_TOP, LA, LB, S0, S1, POLE, CAVE, CORNER, the openings and WIN_* tables.
for _f in ("bldkit", "laundromat", "motel", "motel_inside", "fire_station", "fire_station_inside"):      # the first ones hold the general wall tools
    exec(open(ROOT + "assets/source/buildings/hand_py/%s.py" % _f, encoding="utf-8").read())


# ---------------------------------------------------------------- shells: cut, then paint
def _indoors(p):
    return T < p.x < X1 - T and T < p.z < Z1 - T and p.y < 12.0


def _reveal(c, n):
    """The faces through a wall's thickness in the doorways: stone outside, oak inside."""
    if abs(n.y) > 0.5 and not n.y < -0.9:
        return None
    for ((a, b, y0, y1), along, z0, mk) in ((DOOR_S, "x", 0.0, "f_li"), (GEAR_DOOR, "x", 6.0, "f_wdk"), ((0.55, 1.75, 0.0, 2.3), "z", 3.5, "f_wdk"), ((0.55, 1.75, 4.0, 6.3), "z", 3.5, "f_wdk"),
                                            ((0.55, 1.75, 8.0, 10.3), "z", 3.5, "f_wdk"), ((4.4, 5.6, 4.0, 6.3), "z", 8.5, "f_wdk"), ((6.0, 7.2, 8.0, 10.3), "z", 8.5, "f_wdk")):
        u, v, m = (c.x, c.z, n.x) if along == "x" else (c.z, c.x, n.z)
        if z0 - 0.02 < v < z0 + T + 0.02 and y0 - 0.1 < c.y < y1 + 0.1 and (abs(m) > 0.9 and min(abs(u - a), abs(u - b)) < 0.1 or n.y < -0.9 and a < u < b):
            return mk
    return None


def _rule(shell, base, c, n):
    if shell == "ramp":
        return None  # the visible steps replace the smooth ramp
    if n.y < -0.9 and c.y < 0.01:
        return None
    if c.y > 12.02 and 0.2 < n.y < 0.98 and base != "TowerCap":
        return None  # the coping lies over the pent wall tops
    if base == "WallRail" and min(abs(c.x - g[0]) for g in GUARDS) < 0.04:
        return None  # stair_guard draws the guardrails
    if base == "WallRail":
        return "city_brick" if c.y > 11.9 else "city_plaster"
    if base == "TowerCap":
        return "f_cu"
    if base == "Tower":
        return "city_brick"
    if shell in ("wall", "inner"):
        rev = _reveal(c, n)
        if rev:
            return rev
        return "city_plaster" if shell == "inner" or _indoors(c + n * 0.05) else "city_brick"
    if shell in ("floor", "roof"):
        if n.y > 0.9:
            return "city_roof_tar" if shell == "roof" else "city_wood"
        return "city_plaster" if n.y < -0.9 else "city_concrete"
    return "city_concrete"


cut_levels([o for o in shells() if o["shell"] in ("wall", "inner")], (4.0, 8.0, 12.0))
paint_shells(_rule)
settle_shells()
SPOTS = furniture_spots("fire_station")
WS = WF("x", 0.0, -1)   # street front
WN = WF("x", Z1, 1)     # back alley
WW = WF("z", 0.0, -1)   # west side
WE = WF("z", X1, 1)     # east alley
WSi, WNi, WWi, WEi = WS.inner(T), WN.inner(T), WW.inner(T), WE.inner(T)
WGb, WGg = WF("x", 6.0, -1), WF("x", 6.3, 1)      # the gear room's wall: bay side, gear side
WCh, WCr = WF("z", 3.5, -1), WF("z", 3.8, 1)      # the stair hall's wall: hall side, room side
WPw, WPe = WF("z", 8.5, -1), WF("z", 8.8, 1)      # the wall between the rooms upstairs
XA, XB, ZB = 3.8, X1 - T, Z1 - T


def _slots(side, floors=(0, 1, 2)):
    return [(c - WIN_W, c + WIN_W, 4 * f + 1.0, 4 * f + 2.4) for (s, f, c) in WIN_SLOTS if s == side and f in floors]


def _grow(rects, m):
    return [(a - m, b + m, c - m, d + m) for (a, b, c, d) in rects]


def _in(side, f):      # a window's hole in the finish of the wall inside
    return [(a0 - 0.064, a1 + 0.064, y0 - 0.044, y1 + 0.064) for (a0, a1, y0, y1) in _slots(side, (f,))]


def _door(a0, a1, y0, h=2.3):
    return (a0 - 0.142, a1 + 0.142, y0 - 0.1, y0 + h + 0.15)


# ---------------------------------------------------------------- windows and doors
for i, (ax, face, out, a0, a1, y0, y1) in enumerate(S["boarded"]):
    by_crest = ax == "x" and face == 0.0 and abs((a0 + a1) / 2 - 7.05) < 0.1 and y0 < 6.0  # beside the sign's shield
    window_boarded(WF(ax, face, out), a0, a1, y0, y1, T, 9100 + i, lit=(i == 3), inside=True, max_half=0.92 if by_crest else None)
for i, (W, (a0, a1, y0, y1)) in enumerate([(WS, o) for o in S_OPEN] + [(WN, o) for o in N_OPEN] + [(WW, o) for o in W_OPEN] + [(WE, o) for o in E_OPEN]):
    window_open(W, a0, a1, y0, y1, T, 9200 + i)
    lining(W, a0, a1, y0, y1, "f_gn")
    for (u, v) in ((a0 - 0.075, a0 - 0.002), (a1 + 0.002, a1 + 0.075)):
        W.box("OpenFrame", u, v, y0 + 0.012, y1 - 0.009, 0.0, 0.022, "f_gn")
    inner_casing(W.inner(T), a0, a1, y0, y1, "f_wdk")

doorway(WS, DOOR_S[0], DOOR_S[1], 2.4, T, mk="f_li", step=0.8, state="working", paint="paintwood_red")
door_boards(WSi, DOOR_S[0], DOOR_S[1], 2.4, 0.0, "f_wdk", foot="f_br")
doorway(WGb, GEAR_DOOR[0], GEAR_DOOR[1], 2.3, T, mk="f_wdk", state="working", paint="paintwood_red")
INNER = [(WGb, WGg, GEAR_DOOR[0], GEAR_DOOR[1], 0.0)] + [(WCr, WCh, 0.55, 1.75, 4.0 * f) for f in range(3)] + [(WPe, WPw, 4.4, 5.6, 4.0), (WPe, WPw, 6.0, 7.2, 8.0)]
for f in range(3):
    doorway(WCr, 0.55, 1.75, 2.3, T, mk="f_wdk", y=4.0 * f, state="empty")
doorway(WPe, 4.4, 5.6, 2.3, T, mk="f_wdk", y=4.0, state="working")
doorway(WPe, 6.0, 7.2, 2.3, T, mk="f_wdk", y=8.0, state="broken")
for (Wa, Wb, a0, a1, y) in INNER:
    door_boards(Wa, a0, a1, 2.3, y, "f_wdk", foot="f_br")
    door_boards(Wb, a0, a1, 2.3, y, "f_wdk", foot="f_br")
deco_door(None, 1.2, 2.3 - DOOR_HEAD_GAP, "doorpaint", yaw=70, pitch=90, damage=4, centre=(10.2, 8.115, 6.9))

# ---------------------------------------------------------------- the blown walls, the slide hole
RAG_S, RAG_N = ragged_rects(BAY_W, 9011, top_rows=(1, 3)), ragged_rects(BACK_HOLE, 9021)
RAG_SI, RAG_NI = ragged_rects(BAY_W, 9013, top_rows=(1, 3)), ragged_rects(BACK_HOLE, 9023)
ragged_breach(WS, RAG_S, 9112, "brick", "city_brick")
ragged_breach(WSi, RAG_SI, 9014, "brick", "f_ho")
ragged_breach(WN, RAG_N, 9022, "brick", "city_brick")
ragged_breach(WNi, RAG_NI, 9024, "brick", "f_de")
for (W, H_) in ((WS, BAY_W), (WN, BACK_HOLE)):
    for _q in H_:
        glass_record(W, *_q, T, "hole")   # openings_check: a real hole, open in collision too
_lip = lambda holes, rag: list(holes) + [(a - 0.056, b + 0.056, c - 0.006, d + 0.006) for (a, b, c, d, _l, _r) in rag]
HS, HN, HSI, HNI = _lip(BAY_W, RAG_S), _lip(BACK_HOLE, RAG_N), _lip(BAY_W, RAG_SI), _lip(BACK_HOLE, RAG_NI)
rubble((5.0, 0.0, -0.9), 1.1, 9015, n=10, h=0.28)
rubble((7.6, 0.0, 1.1), 0.9, 9016, n=8, h=0.25)
rubble((10.8, 0.0, Z1 + 0.9), 1.2, 9025, n=12, h=0.28)
rubble((9.6, 0.0, 8.9), 0.8, 9026, n=7, h=0.22)
r = rnd(9027)
for k in range(6):
    a = r.uniform(9.95, 11.65)
    K.sweep_tube("Rebar", K.smooth_path([Vector(WN.P(a, 3.53, -0.15)), Vector(WN.P(a + 0.01, 3.4, -0.15)), Vector(WN.P(a + r.uniform(-0.1, 0.1), 3.5 - r.uniform(0.25, 0.45), -0.15 + r.uniform(-0.12, 0.12)))], 3), 0.011, "f_ru", 8)
r = rnd(9031)
for k in range(14):
    side = r.choice(("l", "r", "t", "t"))
    if side == "t":
        a, y = r.uniform(SLIDE_HOLE[0], SLIDE_HOLE[1]), SLIDE_HOLE[3] + r.uniform(0.0, 0.1)
    else:
        a, y = (SLIDE_HOLE[0] - r.uniform(0.0, 0.07)) if side == "l" else (SLIDE_HOLE[1] + r.uniform(0.0, 0.07)), r.uniform(0.2, SLIDE_HOLE[3])
    for W in (WE, WEi):
        W.obox("BrokenBrick", a, y, 0.01, r.uniform(0.07, 0.12), r.uniform(0.03, 0.045), 0.014 + 0.006 * k, r.choice(("brick", "brick_dk")), tilt=r.uniform(-18, 18))
SLIDE = _grow([SLIDE_HOLE], 0.07)
for (a, sd) in ((2.7, 31), (3.3, 32), (3.9, 33), (4.5, 34)):      # hides the hole from the alley
    tuft("Weeds", WE.P(a, 0.0, 0.5), 0.75, 9040 + sd)

# ---------------------------------------------------------------- the four sides
_portal = [(DOOR_S[0] - 0.225, DOOR_S[1] + 0.225, -0.1, 2.6)]
_bay = [(BAY_E[0] - 0.325, BAY_E[1] + 0.325, -0.1, BAY_E[3] + 0.3)]
plinth(WS, 0.0, X1, _portal + _bay + HS, 9301)
plinth(WN, 0.0, X1, HN, 9302)
plinth(WW, 0.0, Z1, [], 9303, (0, 0))
plinth(WE, 0.0, Z1, _grow([SLIDE_HOLE], 0.21), 9304, (0, 0))
NX, EZ = CORNER_N[1][0] - 0.2, CORNER_E[1][0] - 0.2      # the cornice stops short of the torn corner
for y in (3.96, 7.96):
    belt(WS, 0.0, X1, y, HS, (1, 1), 1)
    belt(WN, 0.0, X1, y, HN, (1, 1), 2)
    belt(WW, 0.0, Z1, y, [], (1, 1), 3)
    belt(WE, 0.0, Z1, y, [], (1, 1), 4)
soldier(WS, 0.3, X1 - 0.3, 8.03, [], 9311)
crown(WS, TW + 0.002, X1, 0, 1, 1)
crown(WE, 0.0, EZ, 1, 0, 2)
crown(WN, 0.0, NX, 1, 0, 3)
crown(WW, TW + 0.002, Z1, 0, 1, 4)
for (x, z, sx, sz, top) in ((0.0, 0.0, 1, 1, 11.98), (X1, 0.0, -1, 1, 11.92), (0.0, Z1, 1, -1, 11.92), (X1, Z1, -1, -1, 8.95)):
    quoins(x, z, sx, sz, 0.67, top, int(x + z * 3))
diamonds(WW, ((4.9, 2.3, 8), (4.9, 6.2, 8), (4.9, 10.2, 8)), 1)
diamonds(WN, ((2.3, 2.3, 7), (2.3, 6.2, 7), (2.3, 10.2, 7)), 2)
diamonds(WE, ((8.9, 6.1, 5), (5.2, 2.4, 5)), 3)
engine_door()
west_bay()
street_door()
flag()
tower()
copper_pipe(WS, X1 - 0.3, TOP - 0.68)
copper_pipe(WN, 0.5, TOP - 0.68)
copper_pipe(WN, 8.66, TOP - 0.68)
copper_pipe(WE, 0.5, TOP - 0.68)
ivy(WW, 6.0, 0.67, 6.4, 9605, spread=0.7, d=0.05)
ivy(WN, 2.4, 0.67, 4.9, 9604, spread=0.7, d=0.05)
ivy(WE, 9.2, 0.67, 5.4, 9603, spread=0.3, d=0.06)
r = rnd(9611)
for (W, a0, a1) in ((WS, 2.6, 4.1), (WS, 12.8, X1), (WN, 0.1, 8.8), (WN, 12.6, X1), (WW, 0.1, Z1), (WE, 5.0, Z1)):
    a = a0 + r.uniform(0.0, 0.4)
    while a < a1:
        K.weeds(W.P(a, 0.0, r.uniform(0.12, 0.2)), r.randint(2, 4), r.uniform(0.18, 0.42), r.randint(0, 9999), r=0.06)
        a += r.uniform(0.8, 2.0)

# ---------------------------------------------------------------- the destroyed back corner
for (W, steps) in ((WN, CORNER_N), (WE, CORNER_E)):
    for (a0, a1, y0, _y1) in steps:
        brick_edge(W, a0 + 0.01, a1 if W is WN else min(a1, ZB), y0, 9051 + int(a0 * 7))
torn_floor(*CORNER, 12.0, 9054, sides="nw", tar=True)
r = rnd(9055)
for k in range(7):
    x, z = r.uniform(CORNER[0] + 0.2, CORNER[1] - 0.2), r.uniform(CORNER[2] + 0.2, CORNER[3] - 0.2)
    for (p, d) in (((x, 11.83, CORNER[2] - 0.05), (0, 1)), ((CORNER[0] - 0.05, 11.83, z), (1, 0))):
        L, dr, s = r.uniform(0.2, 0.5), r.uniform(0.1, 0.4), r.uniform(-0.12, 0.12)
        K.sweep_tube("Rebar", K.smooth_path([Vector(p), Vector((p[0] + d[0] * L * 0.5 + d[1] * s * 0.3, p[1] - 0.02, p[2] + d[1] * L * 0.5 + d[0] * s * 0.3)), Vector((p[0] + d[0] * L + d[1] * s, p[1] - dr, p[2] + d[1] * L + d[0] * s))], 3), 0.011, "f_ru", 8)
with K.sub((11.75, 11.81, CORNER[2] + 0.02), yaw=180, pitch=-52):      # a slab of roof hanging by its felt
    K.slab("HangRoof", [(-0.6, -0.02), (0.62, -0.02), (0.5, -0.5), (0.2, -0.72), (-0.1, -0.6), (-0.45, -0.66)], lambda u, v, w: (u, w, v), 0.03, 0.055, "m_gm")
    for k in range(5):
        K.rb("HangRoof", -0.55 + k * 0.225, -0.34 + k * 0.225, 0.0, 0.033, -0.4 - 0.06 * (k % 3), 0.0, 0.006, "m_wlt" if k % 2 else "m_wd")
rubble((11.8, 8.0, 8.5), 1.1, 9052, n=12, h=0.3)
rubble((X1 + 0.9, 0.0, Z1 + 0.5), 1.2, 9053, n=12, h=0.3)
torn_floor(*CAVE, 8.0, 9061)
rubble((10.8, 4.0, 3.3), 1.2, 9062, n=14, h=0.32)

# ---------------------------------------------------------------- the stair hall
_rise = lambda y, up: [(S0 + 0.25 * k, S0 + 0.25 * (k + 1), y, y + (0.2 * (k + 1) if up else 0.2 * (20 - k)) + 0.005) for k in range(20)]
_slab = lambda y, a0, a1: [(T - 0.1, a0, y + 3.675, y + 4.1), (a1, Z1, y + 3.675, y + 4.1)]      # the floor over it, open between a0 and a1
box("FloorPlate", T - 0.02, 3.5, 0.0, 0.008, T, ZB, "f_gm", collide=False)
box("FloorPlate", 3.5, XA, 0.0, 0.0105, 7.0, ZB, "f_wdk", collide=False)
box("FloorPlate", 3.5, XA, 0.0, 0.0105, 0.55, 1.75, "f_wdk", collide=False)
box("FloorPlate", XA, XB, 0.0, 0.008, 6.3, ZB, "f_gm", collide=False)
floor_tiles(T, 3.5, T, ZB, 0.0, 0.0145, ("f_rdk", "f_ho", "f_li2"), 9401, [(LA[0], LA[1], S0 + 0.1, S1)], 0.4)
floor_tiles(T, 3.5, T, ZB, 4.0, 0.008, ("f_rdk", "f_ho", "f_li2"), 9402, _grow([(LA[0], LA[1], S0, S1)], 0.02) + [(LB[0], LB[1], S0, S1 - 0.1)], 0.4)
floor_tiles(T, 3.5, T, ZB, 8.0, 0.008, ("f_rdk", "f_ho", "f_li2"), 9403, _grow([(LB[0], LB[1], S0, S1)], 0.02) + [(LA[0], LA[1], S0 + 0.1, S1)], 0.4)
for f in range(3):
    y = 4.0 * f
    top, sd = y + 3.985, 9410 + 10 * f
    west = _in("W", f) + (_rise(y, True) + _slab(y, S0 if f == 0 else TW, S1) if f != 1 else [(0.0, Z1, y + 3.675, y + 4.1)])
    core = [_door(0.55, 1.75, y)] + (_rise(y, False) + _slab(y, S0, S1) if f == 1 else [(0.0, Z1, y + 3.675, y + 4.1)])
    glazed(WWi, T, ZB, y, top, west, sd)
    glazed(WCh, T, 7.0, y, top, core, sd + 1)
    glazed(WSi, T, 3.5, y, y + 3.675, ([_door(DOOR_S[0], DOOR_S[1], 0.0, 2.4)] if f == 0 else []) + _in("S", f), sd + 2)
    glazed(WNi, T, 3.65, y, y + 3.675, _in("N", f), sd + 3)
    big_number(WNi, 2.6, y + 2.55, str(f + 1))
    up = [(LA[0], LA[1], S0 if f == 0 else TW, S1)] if f != 1 else [(LB[0], LB[1], S0, S1)]
    pads(T, 3.5, T, ZB, y + 3.7, _grow(up, 0.02), 9440 + f, ("m_wh", "m_cr"), 0.64)
    schoolhouse(1.9, y + 3.69, 8.6, rng=5.5)
flight(LA[0], LA[1], S0, S1, 0.0, 4.0, "f_rdk", ("f_wd", "f_ca"), "f_br")
flight(LB[0] + 0.056, LB[1], S1, S0, 4.0, 8.0, "f_rdk", ("f_wd", "f_ca"), "f_br")
flight(LA[0], LA[1] - 0.056, S0, S1, 8.0, 12.0, "f_rdk", ("f_wd", "f_ca"), "f_br")
for (W, s0, s1, y0, y1) in ((WWi, S0, S1, 0.0, 4.0), (WCh, S1, S0, 4.0, 8.0), (WWi, S0, S1, 8.0, 12.0)):
    wood(stair_skirt(W, s0, s1, y0, y1, "f_wdk"), "f_wdk", int(y0) + 71, 0.3, "z")
for _k, _g in enumerate(GUARDS):
    stair_guard(*_g, "f_wdk", "f_br", "f_wdk", "f_br", None, 821 + _k)
hand_rail(WWi, True, 0.0)
hand_rail(WCh, False, 4.0)
hand_rail(WWi, True, 8.0)
half_wall(4.0, [], _rise(4.0, False))
half_wall(8.0, _rise(8.0, True), [])
alarm_bell(WNi, 0.85, 2.35)
exit_box(WSi, 1.3, 2.83)

# ---------------------------------------------------------------- the engine bays
bay_floor()
_bd = [(BAY_E[0] - 0.165, BAY_E[1] + 0.165, -0.1, BAY_E[3] + 0.135)]
_gd = [_door(GEAR_DOOR[0], GEAR_DOOR[1], 0.0)]
for n, (W, a0, a1, holes, rag) in enumerate(((WSi, XA, XB, HSI + _bd, BAY_W[:1]), (WCr, T, 6.0, [_door(0.55, 1.75, 0.0)], ()), (WGb, XA, XB, _gd + [(9.98, 12.42, 1.1, 2.38)], ()), (WEi, T, 6.0, SLIDE, ()))):
    glazed(W, a0, a1, 0.0, 3.675, holes, 9450 + 10 * n, 2.09, (), ("f_ho", "f_li2"))
tin(XA, XB, T, 6.0, 3.7)
bay_door_back()
tube_fitting(10.9, 3.645, 3.0, 1.3, "z", dead=True)
K.rb("TubeBlock", 10.82, 10.98, 3.64, 3.701, 2.3, 3.7, 0.008, "f_li")
K.rb("TubeBlock", 6.22, 6.38, 3.64, 3.701, 2.3, 3.7, 0.008, "f_li")
tube_fitting(6.3, 3.645, 3.0, 1.3, "z")
light_over("tube", [(6.3, 3.645, 3.0)], "flicker", drop=0.1, rng=8.0, shadow=True)
hose_rack()
duty_board()
for (a, sd, mk, hat) in ((1.0, 1, "f_gm", "f_ye"), (1.5, 2, "f_wdk", "f_ye"), (2.5, 4, "f_gm", "f_rd")):
    turnout(a, sd, mk, hat)
P_ = back_of(WEi, 2.0, 1.79, 0.014)
B = Batch("PegRail")
B.plate(back_of(WEi, 1.75, 1.79, 0.011), [(-1.0, -0.045), (1.0, -0.045), (1.0, 0.045), (-1.0, 0.045)], 0.0, 0.022, "f_wd", 0.006)
B.done()
K.sweep_tube("Peg", [P_(0, 0.0, 0.0), P_(0, 0.0, 0.1), P_(0, 0.04, 0.125)], 0.011, "f_br", 8)      # one coat gone
extinguisher(4.85)
exit_box(WGb, 5.0, 2.66)
with clutter("Engine", col=("fixed", ENGINE_BOX), separate=True):
    engine()

# ---------------------------------------------------------------- the gear room
floor_tiles(XA, XB, 6.3, ZB, 0.0, 0.0145, ("f_gn", "f_sg", "f_li2"), 9501, [], 0.5)
_blue = ("f_de", "f_nv", "f_sk", "f_li2")
for n, (W, a0, a1, holes) in enumerate(((WGg, XA, XB, _gd), (WNi, 3.65, XB, HNI + _in("N", 0)), (WEi, 6.3, ZB, _in("E", 0)), (WCr, 6.3, 7.0, []))):
    slump(W, a0, a1, 0.016, 3.68, holes, 9510 + n, _blue, split=1.3)
pads(XA, XB, 6.3, ZB, 3.7, _grow([POLE], 0.12), 9520, ("m_wh", "m_s2"), 0.62)
batten_light(5.2, 3.7, 8.0, "x", "blink", rng=6.5)
with K.sub((9.95, 3.69, 8.0), roll=-17):      # a dead fitting hanging by one end
    tube_fitting(0.65, 0.0, 0.0, 1.3, "x", dead=True)
K.sweep_tube("TubeCable", [(11.25, 3.69, 8.0), (11.24, 3.5, 8.0), (11.2, 3.32, 8.0)], 0.007, "f_bk", 8)
fire_pole()

# ---------------------------------------------------------------- the bunk room
boards(XA, 8.5, T, ZB, 4.0, ("f_wd", "f_ca"), 9530, _grow([POLE], 0.1))
bunk = lambda a, v, r: "f_nv" if r.random() < 0.88 else "f_de"
for n, (W, a0, a1, holes) in enumerate(((WSi, XA, 8.5, _in("S", 1)), (WCr, T, 7.0, [_door(0.55, 1.75, 4.0)]), (WNi, 3.65, 8.5, _in("N", 1)), (WPw, T, ZB, [_door(4.4, 5.6, 4.0)]))):
    tiles("Bead", W, a0, a1, 4.11, 5.05, 0.13, 0.94, holes, bunk, 9540 + n, w=0.014, b=0.006, g=0.002, chip=0.02)
    tiles("BunkBoard", W, a0, a1, 5.1, 7.62, 1.1, 1.26, holes, lambda a, v, r: "f_ho" if r.random() < 0.85 else "f_li2", 9550 + n, w=0.012, b=0.004, g=0.006, chip=0.0, gone=lost(W, 9550 + n, level=0.64, k=0.6))
    foot_rail(W, a0, a1, 4.0, holes, "f_nv", 5.075)
    rail(W, a0, a1, 7.66, holes, "f_wdk", "Cove", 0.045)
tiles("CeilPlank", Ceiling(7.7), XA, 8.5, T, ZB, 2.2, 0.18, [], lambda a, y, r: "f_ho" if r.random() < 0.8 else "f_li2", 9560, w=0.014, b=0.006, g=0.005, chip=0.0, gone=lost(Ceiling(7.7), 9560, level=0.62, k=0.9))
schoolhouse(6.2, 7.69, 2.6, "dead")
schoolhouse(6.2, 7.69, 6.0, "flicker")
for (zc, nm) in ((3.2, "RUIZ"), (4.9, "OKADA"), (6.5, "BELL")):      # over the three beds (fire_station.tscn)
    name_plate(WCr, zc, 5.98, nm)

# ---------------------------------------------------------------- the day room
_cave = _grow([CAVE], 0.14)
boards(8.8, XB, T, ZB, 4.0, ("f_ca", "f_wd"), 9570)
for n, (W, a0, a1, holes) in enumerate(((WSi, 8.8, XB, _in("S", 1)), (WPe, T, ZB, [_door(4.4, 5.6, 4.0)]), (WNi, 8.8, XB, _in("N", 1)), (WEi, T, ZB, _in("E", 1)))):
    paneling(W, a0, a1, 4.1, 4.98, holes, 9580 + n, ("f_wd", "f_ca"), 0.16)
    cross_paper(W, a0, a1, 5.02, 7.64, holes, 9590 + n)
    foot_rail(W, a0, a1, 4.0, holes, "f_wdk", 5.0, 0.04 if n % 2 else 0.03)
    rail(W, a0, a1, 7.66, holes, "f_wdk", "Cove", 0.045 if n % 2 else 0.036)
pads(8.8, XB, T, ZB, 7.7, _cave, 9600, ("m_cr", "m_s2"), 0.6)
schoolhouse(10.9, 7.69, 6.9)
district_map()

# ---------------------------------------------------------------- the chief's office
boards(XA, 8.5, T, ZB, 8.0, ("f_wdk", "f_wd"), 9610)
for n, (W, a0, a1, holes) in enumerate(((WSi, XA, 8.5, _in("S", 2)), (WCr, T, 7.0, [_door(0.55, 1.75, 8.0)]), (WNi, 3.65, 8.5, _in("N", 2)), (WPw, T, ZB, [_door(6.0, 7.2, 8.0)]))):
    walnut(W, a0, a1, 8.1, 10.35, holes, 9620 + n)
    tiles("OfficePaper", W, a0, a1, 10.4, 11.64, 0.55, 1.24, holes, lambda a, v, r: "f_ma" if r.random() < 0.85 else "f_rdk", 9630 + n, w=0.0085, b=0.0, g=0.002, chip=0.0, gone=lost(W, 9630 + n, level=0.66))
    foot_rail(W, a0, a1, 8.0, holes, "f_wdk", 10.375, 0.055)
    rail(W, a0, a1, 11.66, holes, "f_wdk", "Cove", 0.045)
tin(XA, 8.5, T, ZB, 11.7)
schoolhouse(6.2, 11.66, 4.5, R=0.2)
K.rb("LampBlock", 6.08, 6.32, 11.65, 11.701, 4.38, 4.62, 0.01, "f_li")
r = rnd(9401)
for k in range(4):
    crew_photo(2.65 + k * 0.85, 9.75 + r.uniform(-0.05, 0.05), 4 + k % 3, r.uniform(-5, 5), k)
desk_lamp(furniture_xf("fire_station", "TeacherDeskChief"), -0.35, -0.3)   # the chief's desk lamp, still on

# ---------------------------------------------------------------- the store
_torn = [(a - 0.05, b + 0.05, c - 0.05, d + 1.0) for (a, b, c, d) in CORNER_N]
_torne = [(a - 0.05, b + 0.05, c - 0.05, d + 1.0) for (a, b, c, d) in CORNER_E]
boards(8.8, XB, T, ZB, 8.0, ("f_wd", "f_wdk"), 9640, _grow([CAVE], 0.05) + [(8.75, 9.46, 0.4, 2.2)])      # none under the shelf
_store = ("f_sg", "f_li2", "f_ho", "f_li2")
for n, (W, a0, a1, holes) in enumerate(((WSi, 8.8, XB, _in("S", 2)), (WPe, T, ZB, [_door(6.0, 7.2, 8.0)]), (WNi, 8.8, XB, _in("N", 2) + _torn), (WEi, T, ZB, _in("E", 2) + _torne))):
    slump(W, a0, a1, 8.012, 11.68, holes, 9650 + n, _store, split=9.35)
tiles("CeilPlank", Ceiling(11.7), 8.8, XB, T, ZB, 2.0, 0.2, _grow([CORNER], 0.14), lambda a, y, r: r.choice(("f_wd", "f_wd", "f_ca")), 9660, w=0.016, b=0.006, g=0.005, chip=0.0, gone=lost(Ceiling(11.7), 9660, level=0.6, k=0.9))
tube_fitting(10.0, 11.686, 5.6, 1.3, "x")
light_over("tube", [(10.0, 11.686, 5.6)], "on", drop=0.1, rng=5.5)
litter()

# ---------------------------------------------------------------- the roof
roof_stuff()
for (x0, x1, z0, z1) in ((5.0, 7.0, 6.2, 7.0), (9.5, 11.5, 1.25, 1.95)):
    box("Puddle", x0, x1, 12.002, 12.0165, z0, z1, "city_grime", collide=False)
_f = lambda W, a0, a1, y0=0.0, y1=12.4: (W, a0, a1, y0, y1)
cull_hidden([_f(q, 0.0, e) for (W, e) in ((WS, X1), (WN, X1), (WW, Z1), (WE, Z1)) for q in (W, W.inner(T))] + [_f(W, 0.0, X1) for W in (WGb, WGg, WCh, WCr, WPw, WPe)], (0.0, 4.0, 8.0, 12.0))
