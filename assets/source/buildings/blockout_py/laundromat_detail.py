# SUDS-O-MAT, detail pass. Run from laundromat.py after the collision pieces exist
# (start(..., detail=True)): this file paints the visible shells and places the hand-shaped parts
# of hand_py/laundromat.py and the solid clutter (washers, dryers, folding table, the fallen
# bathtub, a cart, rubble). Godot world coordinates (lib.py). Names used from laundromat.py: T, X1,
# Z1, PZ, AX, TOP, SL, SX0, SX1, STAIR_HOLE, the openings and WIN_* tables.
exec(open(ROOT + "assets/source/buildings/hand_py/bldkit.py", encoding="utf-8").read())
exec(open(ROOT + "assets/source/buildings/hand_py/laundromat.py", encoding="utf-8").read())


# ---------------------------------------------------------------- shells: cut, then paint
def _indoors(p):
    return T < p.x < X1 - T and T < p.z < Z1 - T and p.y < 8.0


def _reveal(c, n):
    """The faces through a wall's thickness: painted jambs in the doorways, brick where it blew out."""
    for (q, z0, mk) in ((DOOR_FRONT, 0.0, "l_wh"), (DOOR_BACK, PZ, "l_nv"), (DOOR_A, PZ, "l_tw"), (DOOR_B, PZ, "l_tw")):
        if z0 - 0.02 < c.z < z0 + T + 0.02 and q[2] - 0.1 < c.y < q[2] + 3.9 and ((abs(n.x) > 0.9 and min(abs(c.x - q[0]), abs(c.x - q[1])) < 0.12) or (n.y < -0.9 and q[0] < c.x < q[1])):
            return mk
    thru = (c.z < T or c.z > Z1 - T) and abs(n.x) > 0.9 and 0.31 < c.x < X1 - 0.31 or (c.x < T or c.x > X1 - T) and abs(n.z) > 0.9 and 0.31 < c.z < Z1 - 0.31
    return "city_brick" if thru else None


def _rule(shell, base, c, n):
    if c.y > 8.02 and 0.2 < n.y < 0.98:
        return None  # the coping lies over the pent wall tops
    if shell == "ramp" or base == "WallRail":
        return None  # visible steps and railings replace them
    if n.y < -0.9 and c.y < 0.01:
        return None
    if shell in ("wall", "inner"):     # what shows where a tile, a board or the paper is gone
        if n.y > 0.9:
            return "city_concrete"
        rev = _reveal(c, n)
        if rev:
            return rev
        if shell == "wall" and not _indoors(c + n * 0.05):
            return "city_concrete" if c.y < 4.0 else "city_brick"
        return "city_plaster"
    if shell in ("floor", "roof"):
        if n.y > 0.9:
            return "city_roof_tar" if shell == "roof" else "city_wood"
        return "city_plaster" if n.y < -0.9 else "city_concrete"
    return "city_concrete"


cut_levels([o for o in shells() if o["shell"] in ("wall", "inner")], (4.0,))
paint_shells(_rule)
settle_shells()
SPOTS = furniture_spots("laundromat")
WF_F, WF_B, WF_W, WF_E = WF("x", 0.0, -1), WF("x", Z1, 1), WF("z", 0.0, -1), WF("z", X1, 1)


def _slots(side, floors=(0, 1)):
    return [(c - WIN_W, c + WIN_W) + _wy(s, f) for (s, f, c) in WIN_SLOTS if s == side and f in floors]


def _grow(rects, m):
    return [(a - m, b + m, c - m, d + m) for (a, b, c, d) in rects]


def _in(side, floors):      # a window's hole in the finish of the wall inside
    return [(a0 - 0.064, a1 + 0.064, y0 - 0.044, y1 + 0.064) for (a0, a1, y0, y1) in _slots(side, floors)]


def _door(q):
    return (q[0] - 0.134, q[1] + 0.134, q[2] - 0.1, q[3] + 0.134)


# ---------------------------------------------------------------- windows and doors
for i, (ax, face, out, a0, a1, y0, y1) in enumerate(S["boarded"]):
    window_boarded(WF(ax, face, out), a0, a1, y0, y1, T, 7200 + i, lit=(i in (1, 5)), inside=True)
i = 0
for (W, opens) in ((WF_F, F_OPEN), (WF_B, S_OPEN), (WF_W, W_OPEN), (WF_E, E_OPEN)):
    for (a0, a1, y0, y1) in opens:
        window_open(W, a0, a1, y0, y1, T, 7300 + i)
        lining(W, a0, a1, y0, y1)
        for (u, v, p, q) in ((a0 - 0.075, a0 - 0.002, y0, y1), (a1 + 0.002, a1 + 0.075, y0, y1)):
            W.box("OpenFrame", u, v, p, q - 0.009, 0.0, 0.022, "l_tw")
        inner_casing(W.inner(T), a0, a1, y0, y1, "l_tw")
        i += 1
doorway(WF_F, DOOR_FRONT[0], DOOR_FRONT[1], 2.4, T, mk="l_ch", step=0.0, state="empty")
doorway(WF("x", PZ, -1), DOOR_BACK[0], DOOR_BACK[1], 2.3, T, mk="l_nv", state="working", paint="paintwood")
doorway(WF("x", PZ + T, 1), DOOR_A[0], DOOR_A[1], 2.3, T, mk="l_tw", y=4.0, state="working", paint="paintwood_green")
doorway(WF("x", PZ + T, 1), DOOR_B[0], DOOR_B[1], 2.3, T, mk="l_tw", y=4.0, state="broken")
door_trim(WF_F, DOOR_FRONT[0], DOOR_FRONT[1], 2.4, mk="l_ch")
door_trim(WF("x", PZ, -1), DOOR_BACK[0], DOOR_BACK[1], 2.3, mk="l_nv")
for q in (DOOR_A, DOOR_B):
    door_trim(WF("x", PZ + T, 1), q[0], q[1], 2.3, 4.0)
    door_trim(WF("x", PZ, -1), q[0], q[1], 2.3, 4.0)

# ---------------------------------------------------------------- blown walls, slide hole
RAG_W, RAG_B = ragged_rects(BLOWN_W, 7501, ch=0.15, top_rows=(2, 3)), ragged_rects(BLOWN_BACK, 7505, ch=0.15, top_rows=(2, 3))
RAG_WI, RAG_BI = ragged_rects(BLOWN_W, 7503, ch=0.15, top_rows=(2, 3)), ragged_rects(BLOWN_BACK, 7507, ch=0.15, top_rows=(2, 3))
ragged_breach(WF_W, RAG_W, 7502, "brick", "l_sky")
ragged_breach(WF_W.inner(T), RAG_WI, 7504, "brick", "l_cr")
ragged_breach(WF_B, RAG_B, 7506, "brick", "l_sky")
ragged_breach(WF_B.inner(T), RAG_BI, 7508, "brick", "l_gn")
for (W, H_) in ((WF_W, BLOWN_W), (WF_B, BLOWN_BACK)):
    for _q in H_:
        glass_record(W, *_q, T, "hole")   # openings_check: a real hole, open in collision too
_lip = lambda holes, rag: list(holes) + [(a - 0.056, b + 0.056, c - 0.006, d + 0.006) for (a, b, c, d, _l, _r) in rag]
HW, HB, HWI, HBI = _lip(BLOWN_W, RAG_W), _lip(BLOWN_BACK, RAG_B), _lip(BLOWN_W, RAG_WI), _lip(BLOWN_BACK, RAG_BI)
rubble((-0.9, 0.0, 3.5), 1.1, 7511, n=12, h=0.3)
rubble((0.9, 0.0, 3.4), 0.6, 7512, n=7, h=0.2)
rubble((1.5, 0.0, Z1 + 0.9), 1.0, 7513, n=11, h=0.28)
r = rnd(7521)
for k in range(11):
    side = r.choice(("l", "r", "t", "t"))
    if side == "t":
        a, y = r.uniform(SLIDE_HOLE[0], SLIDE_HOLE[1]), SLIDE_HOLE[3] + r.uniform(0.0, 0.1)
    else:
        a, y = (SLIDE_HOLE[0] - r.uniform(0.0, 0.07)) if side == "l" else (SLIDE_HOLE[1] + r.uniform(0.0, 0.07)), r.uniform(0.2, SLIDE_HOLE[3])
    for W in (WF_B, WF_B.inner(T)):
        W.obox("BrokenBrick", a, y, 0.02 + 0.0065 * (k % 5), r.uniform(0.07, 0.12), r.uniform(0.03, 0.045), 0.02, r.choice(("brick", "brick_dk")), tilt=r.uniform(-18, 18))
SLIDE = _grow([SLIDE_HOLE], 0.07)

# ---------------------------------------------------------------- the four sides
_th = lambda s: [trim_hole(*q) for q in _slots(s)]
facade(WF_F, 0.0, X1, [_door(DOOR_FRONT)] + _th("F"), _th("F"), [], (1, CORNER_F))
facade(WF_B, 0.0, X1, HB + SLIDE + _th("S"), _th("S"), [], None)
facade(WF_W, 0.0, Z1, HW + _th("W"), _th("W"), [], None)
facade(WF_E, 0.0, Z1, _th("E"), _th("E"), [], (0, CORNER_E))
for a in (0.02, 3.4, 5.3, X1 - 0.32):
    washboard(a)
outside_bits()
wall_ac(WF_B, 6.5, 4.25, 7401)
wall_ac(WF_W, 5.4, 4.25, 7402)
downspout(WF_B, 4.4, TOP - 0.55)
downspout(WF_W, 7.0, TOP - 0.55)
downspout(WF_E, 7.1, TOP - 0.55)
ivy(WF_B, 6.15, 0.0, 4.6, 7951)
ivy(WF_W, 10.2, 0.0, 5.0, 7952)
r = rnd(7961)
for (W, a0, a1) in ((WF_B, 2.8, 7.4), (WF_B, 8.8, X1), (WF_W, 5.3, Z1), (WF_W, 0.1, 1.8), (WF_E, 0.1, Z1), (WF_F, 0.2, 3.3), (WF_F, 5.8, X1)):
    a = a0 + r.uniform(0.0, 0.4)
    while a < a1:
        K.weeds(W.P(a, 0.0, r.uniform(0.06, 0.13)), r.randint(2, 3), r.uniform(0.18, 0.38), r.randint(0, 9999), r=0.06)
        a += r.uniform(1.1, 2.8)
torn_corner()
rubble((7.7, 4.0, 1.3), 0.8, 7552, n=10, h=0.3)
rubble((X1 - 0.9, 0.0, -0.95), 0.8, 7553, n=9, h=0.28)   # kept off the side street's pavement

# ---------------------------------------------------------------- the wash hall
box("FloorPlate", T, X1 - T, 0.0, 0.0115, T, PZ, "l_gm", collide=False)
checker(T, X1 - T, T, PZ, 7531, (1.95, 3.8))
SWASH = [(0.82, 3.18, 0.0, 0.93), (4.02, 6.38, 0.0, 0.93)]      # tile nobody sees behind the machines
hall_wall(WF_F.inner(T), T, X1 - T, [_door(DOOR_FRONT)] + _in("F", (0,)), 21)
hall_wall(WF_W.inner(T), T, PZ, HWI + _in("W", (0,)), 22)
hall_wall(WF_E.inner(T), T, PZ, _in("E", (0,)), 23, low=SWASH)
hall_wall(WF("x", PZ, -1), T, X1 - T, [_door(DOOR_BACK)], 24, low=[(5.07, 8.53, 0.0, 1.9)])
TROFFERS = ((4.5, 1.8, True), (6.4, 5.0, True), (2.6, 6.0, False))
drop_ceiling(T, X1 - T, T, PZ, 3.684, CAVE_FLOOR, 7541, [(x, z) for (x, z, _l) in TROFFERS])
for (x, z, live) in TROFFERS:
    troffer(x, 3.675, z, live)
light_over("tube", [(4.5, 3.7, 1.8)], "on", rng=7.0, shop=True, shadow=True)
light_over("tube", [(6.4, 3.7, 5.0)], "flicker", rng=6.0)
WASH = ((0.8, "shut"), (1.6, "open"), (2.4, "shut"), (3.2, "gone"), (4.0, "shut"), (4.8, "open"), (5.6, "shut"))
with clutter("Washers", col=("fixed", (8.04, 8.69, 0.015, 0.95, 0.81, 3.19)), separate=True):
    for k in (0, 1, 2):
        washer(WASH[k][0], 7600 + k, WASH[k][1])
washer(WASH[3][0], 7603, "gone")
with clutter("Washers", col=("fixed", (8.04, 8.69, 0.015, 0.95, 4.01, 6.39)), separate=True):
    for k in (4, 5, 6):
        washer(WASH[k][0], 7600 + k, WASH[k][1])
with clutter("Dryers", col=("fixed", (5.05, 8.55, 0.015, 1.95, PZ - 0.62, PZ - 0.01)), separate=True):
    dryer_bank()
with clutter("FoldTable", col=("fixed", (4.3, 6.3, 0.82, 0.88, 2.6, 3.6)), separate=True):
    folding_table()
laundry_basket(4.78, 0.88, 2.95, 8)
stack(5.4, 5.85, 0.8795, 2.9, 3.28, ("l_rd", "l_sky3", "l_tw", "l_ye3", "l_gn"), 5)
stack(5.0, 5.3, 0.8795, 3.2, 3.5, ("l_tw", "l_tw", "l_pk"), 9)
carts()
soap_machine()
price_board()
wall_clock(4.0, 2.85)
exit_sign()

# ---------------------------------------------------------------- the caved floor and the tub
torn_floor(*CAVE_FLOOR, 4.0, 7561)
rubble((2.72, 0.0, 3.85), 0.55, 7562, n=12, h=0.3)
tub()
K.pipe("TornPipe", K.smooth_path([(3.05, 3.74, 4.4), (3.04, 3.45, 4.4), (2.92, 3.12, 4.3), (2.75, 2.95, 4.2)], 4), 0.028, "l_co", sides=14)
K.pipe("TornPipe", K.smooth_path([(1.35, 3.74, 3.3), (1.35, 3.5, 3.31), (1.48, 3.25, 3.4)], 4), 0.03, "l_gm", sides=14)

# ---------------------------------------------------------------- the back strip and the stair
box("FloorPlate", T, X1 - T, 0.0, 0.015, PZ + T, SL[0] - 0.1, "city_concrete", collide=False)
box("FloorPlate", T, STAIR_HOLE[0], 0.0, 0.015, SL[0] - 0.1, Z1 - T, "city_concrete", collide=False)
box("FloorPlate", STAIR_HOLE[1], X1 - T, 0.0, 0.015, SL[0] - 0.1, Z1 - T, "city_concrete", collide=False)
WBi, WP2 = WF("x", Z1 - T, -1), WF("x", PZ + T, 1)
_under = [(SX1 + 0.02 + 0.25 * k, SX1 + 0.27 + 0.25 * k, 0.0, 3.7 - 0.2 * k) for k in range(19)]
block_wall(WP2, T, X1 - T, 0.016, 3.68, [_door(DOOR_BACK)], 31)
block_wall(WBi, T, X1 - T, 0.016, 3.98, HBI + SLIDE + _under, 32)
block_wall(WF_W.inner(T), PZ + T, Z1 - T, 0.016, 3.68, [], 33)
block_wall(WF_E.inner(T), PZ + T, Z1 - T, 0.016, 3.68, [], 34)
block_wall(WF("x", SL[0] - 0.1, -1), STAIR_HOLE[0], STAIR_HOLE[1], 0.016, 3.68, [], 35)
block_wall(WF("z", STAIR_HOLE[0], -1), SL[0] - 0.1, Z1 - T, 0.016, 3.68, [], 36)
plank_ceiling(T, X1 - T, PZ + T, SL[0] - 0.1, 3.7, [], ("l_cr", "l_wh"), 41)
plank_ceiling(T, STAIR_HOLE[0], SL[0] - 0.1, Z1 - T, 3.7, [], ("l_cr", "l_wh"), 42)
plank_ceiling(STAIR_HOLE[1], X1 - T, SL[0] - 0.1, Z1 - T, 3.7, [], ("l_cr", "l_wh"), 43)
stair_flight()
landing_rail()
water_heater(0.75, 8.0)
mop_bucket(7.2, 8.0)
fuse_box(5.75, 1.6)
slop_sink(WF_W.inner(T), 9.15)
shelf_row(WP2, 1.95, 1.75, 1.3)
dome_lamp(5.6, 3.688, 8.25, "on", rng=5.0)        # the corridor
dome_lamp(1.4, 3.688, 9.2, "dead")                # the back room

# ---------------------------------------------------------------- the apartments and their hall
WAi, WBa = WF("z", AX, -1), WF("z", AX + T, 1)
WFi, WWi, WEi, WPi = WF_F.inner(T), WF_W.inner(T), WF_E.inner(T), WF("x", PZ, -1)
paper_wall(WFi, T, AX, 4.0, 7.62, _in("F", (1,)), 51)
paper_wall(WWi, T, PZ, 4.0, 7.62, _in("W", (1,)), 52)
paper_wall(WPi, T, AX, 4.0, 7.62, [_door(DOOR_A)], 53)
paper_wall(WAi, T, PZ, 4.0, 7.62, [(6.55, 7.13, 3.9, 6.19)], 54)        # the wardrobe and the bookcase stand into these walls
tin_ceiling(T, AX, T, PZ, 7.7)
_cor = [(CORNER_F[0][0] - 0.03, 9.1, 4.97, 9.0), (CORNER_F[1][0] - 0.03, 6.7, 6.17, 9.0)]
_core = [(-0.1, CORNER_E[0][1] + 0.03, 4.97, 9.0), (2.3, CORNER_E[1][1] + 0.03, 6.17, 9.0)]
board_wall(WFi, AX + T, X1 - T, 4.0, 7.62, _in("F", (1,)) + _cor, 55)
board_wall(WEi, T, PZ, 4.0, 7.62, _in("E", (1,)) + _core, 56)
board_wall(WPi, AX + T, X1 - T, 4.0, 7.62, [_door(DOOR_B)], 57)
board_wall(WBa, T, PZ, 4.0, 7.62, [(6.56, 7.14, 3.9, 5.79)], 58)
plank_ceiling(AX + T, X1 - T, T, PZ, 7.7, [(CORNER[0] - 0.08, 9.0, 0.0, CORNER[3] + 0.08)], ("l_cr", "l_wlt"), 44, ph=0.22)
bead_wall(WP2, T, X1 - T, 4.0, [_door(DOOR_A), _door(DOOR_B)], 61)
bead_wall(WBi, T, X1 - T, 4.0, _in("S", (1,)), 62)
bead_wall(WWi, PZ + T, Z1 - T, 4.0, _in("W", (1,)), 63)
bead_wall(WEi, PZ + T, Z1 - T, 4.0, [], 64)
plank_ceiling(T, X1 - T, PZ + T, Z1 - T, 7.7, [], ("l_cr", "l_ptl"), 45)
for (c, mk, torn, rod) in ((1.5, "l_or", False, (0.45, 2.36)), (3.2, "l_or", True, (2.44, 4.2)), (5.7, "l_gn", True, (4.75, 6.5))):
    curtains(WFi, c - WIN_W, c + WIN_W, 5.0, 6.4, mk, int(c * 10), torn, rod)
curtains(WWi, 5.4 - WIN_W, 5.4 + WIN_W, 5.0, 6.4, "l_or", 7)
rug(0.6, 1.36, 5.0, 6.9, 4.0, ("l_ma", "l_ca", "l_cr"), 1)
rug(5.2, 7.6, 2.6, 4.4, 4.0, ("l_nv", "l_tc", "l_cr"), 2)
rug(3.0, 7.2, 7.95, 8.95, 4.0, ("l_gn", "l_ca", "l_cr"), 3)
kitchen()
wall_cabinets()
picture(WAi, 5.0, 5.8, 0.8, 0.6, "duck", -4)
picture(WBa, 3.6, 5.8, 0.8, 0.6, "ship", 3)
mailboxes(WP2, 4.0, 5.45)
dome_lamp(2.6, 7.672, 1.8, "on")                  # apartment A
dome_lamp(6.2, 7.688, 4.6, "flicker")             # apartment B
dome_lamp(4.5, 7.688, 8.25, "on", rng=5.0)        # the hall
dome_lamp(1.4, 7.688, 9.9, "blink", rng=4.5)      # the landing
floor_litter()

# ---------------------------------------------------------------- the roof
roof_bits()
box("Puddle", 3.2, 5.2, 8.002, 8.0165, 2.7, 3.4, "city_grime", collide=False)
_f = lambda W, a1, y0=0.0, y1=8.6: (W, 0.0, a1, y0, y1)
cull_hidden([_f(q, X1 if q.axis == "x" else Z1) for W in (WF_F, WF_B, WF_W, WF_E) for q in (W, W.inner(T))]
            + [_f(WPi, X1), _f(WP2, X1), (WAi, 0.0, PZ, 4.0, 7.7), (WBa, 0.0, PZ, 4.0, 7.7), (WF("x", SL[0] - 0.1, -1), SX1, SX0, 0.0, 3.7)], (0.0, 4.0, 8.0))
