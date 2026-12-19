# STARLITE MOTEL, the small map's motel (docs/decisions/2026-12-10-small-map-redesign.md): two
# floors in an L round a court, a balcony walk along the room doors, a stair in the wing up to
# the roof (the small map's second direct roof access). Footprint x 0..18, z 0..16.4: the wing
# (lobby, stair, room 205) x 12.9..18 with its front on the street at z 0; the room bar
# x 0..12.9, z 10..16.4, its doors on the court side (z 10).
# Route through it (plan v5): in by the blown court wall of room 102, through the connecting
# door into room 103, out by the blown hole in 103's back wall, never straight across. A
# slide-only hole in the west end wall, a caved roof and floor in room 202, room 201's back
# corner torn open.
# DETAIL = False builds the blockout (visible -convcol boxes); True keeps the same collision as
# invisible bodies and dresses it (motel_detail.py).
DETAIL = globals().get("DETAIL", True)
PY = __import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/")
exec(open(PY + ("detail.py" if DETAIL else "lib.py")).read())
start((9.0, 0.0, 8.2), detail=DETAIL)
T = 0.3
X1, Z1 = 18.0, 16.4
WX = 12.9   # the wing's west (court) wall
CZ = 10.0   # the bar's court wall
TOP = 8.6   # parapet 0.6 over the roof
ROOMS = ((0.3, 4.15), (4.45, 8.45), (8.75, 12.9))  # 101..103 / 201..203, inside x
PARTS = (4.15, 8.45)                               # the partitions' west faces (0.3 thick)

exec(open(PY + "window_mix.py").read())
WIN_SEED = 23
WIN_W = 0.7  # half a window's width; sills 1.0 over each floor, heads at 2.4
# Slots: (side, floor, center along the wall). S the back wall (z 16.4), C the court wall
# (z 10), F the wing's street front (z 0), E the wing's east wall, V the wing's court wall
# (x 12.9), W the bar's west end.
WIN_SLOTS = ([("S", 0, 2.2), ("S", 0, 6.5), ("S", 0, 15.5), ("S", 1, 6.5), ("S", 1, 10.7), ("S", 1, 15.5)]
             + [("C", 0, 3.2), ("C", 0, 11.8), ("C", 1, 3.2), ("C", 1, 7.5), ("C", 1, 11.8)]
             + [("E", 0, 3.5), ("E", 0, 7.0), ("E", 1, 3.5), ("E", 1, 7.0), ("E", 1, 12.4)]
             + [("V", 0, 2.2), ("V", 1, 2.2), ("V", 1, 6.0)]
             + [("W", 1, 11.5)])
WIN_CLOSED = set()  # forced boarded by the sightline probe once the motel stands on the map
WIN_OPENED = set()
WIN_OPEN = set(mix_windows(WIN_SLOTS, WIN_SEED, closed=WIN_CLOSED, opened=WIN_OPENED))


def _win(side):
    return [(c - WIN_W, c + WIN_W, 4 * f + 1.0, 4 * f + 2.4) for (s, f, c) in WIN_SLOTS if s == side and (s, f, c) in WIN_OPEN]


def _boards(side, fn, face, out):
    for (s, f, c) in WIN_SLOTS:
        if s == side and (s, f, c) not in WIN_OPEN:
            fn(face, c - WIN_W, c + WIN_W, 4 * f + 1.0, 4 * f + 2.4, out)


# ---------------- Openings ----------------
DOOR_LOBBY = (13.9, 15.1, 0.0, 2.4)     # street door, its glass door gone
WIN_LOBBY = (15.6, 17.3, 0.8, 2.6)      # the lobby's picture window, smashed out
DOOR_COURT = (4.0, 5.2, 0.0, 2.3)       # wing court wall (along z): lobby to the court
DOOR_BALC = (8.45, 9.65, 4.0, 6.3)        # wing court wall, floor 2: onto the balcony
ROOM_DOORS = {(0, 0): (0.9, 2.1), (0, 2): (9.3, 10.5), (1, 0): (0.9, 2.1), (1, 1): (5.0, 6.2), (1, 2): (9.3, 10.5)}  # (floor, room): x0, x1
BLOWN_FRONT = [(4.9, 8.0, 0.0, 2.9), (5.5, 7.4, 2.9, 3.5)]   # room 102's court wall, blown in
BLOWN_BACK = [(9.4, 12.2, 0.0, 2.8), (10.0, 11.6, 2.8, 3.4)]  # room 103's back wall, blown out
LINK = (12.0, 13.2, 0.0, 2.3)            # the connecting door 102 -> 103 (along z)
SLIDE_HOLE = (14.6, 15.8, 0.0, 1.25)     # west end wall, alley side: slide-only (crouch height 1.01)
CORNER_S = [(0.0, 2.8, 5.0, TOP), (2.8, 3.6, 6.2, TOP)]     # room 201's back corner, torn open
CORNER_W = [(13.6, Z1, 5.0, TOP), (12.8, 13.6, 6.2, TOP)]
CORNER = (T, 3.2, 13.2, Z1 - T)          # the roof gone over it
CAVE_ROOF = (5.2, 7.8, 11.6, 14.6)       # the roof caved into room 202
CAVE_FLOOR = (5.7, 7.3, 12.3, 13.9)      # and on through its floor into room 102

S_OPEN, C_OPEN, E_OPEN, V_OPEN, W_OPEN = _win("S"), _win("C"), _win("E"), _win("V"), _win("W")

# ---------------- Outer walls ----------------
wall_x("WallFront", 0.0, T, WX, X1, 0.0, TOP, [DOOR_LOBBY, WIN_LOBBY], top_crest=True, high=0.0)
wall_x("WallBack", Z1 - T, Z1, 0.0, X1, 0.0, TOP, BLOWN_BACK + CORNER_S + S_OPEN, crested=CORNER_S, top_crest=True, high=Z1)
_boards("S", boards_x, Z1, 1)
court_doors = [(a, b, 4.0 * f, 4.0 * f + 2.3) for ((f, k), (a, b)) in ROOM_DOORS.items()]
wall_x("WallCourt", CZ, CZ + T, 0.0, WX, 0.0, TOP, BLOWN_FRONT + court_doors + C_OPEN, top_crest=True, high=CZ)
_boards("C", boards_x, CZ, -1)
wall_z("WallEast", X1 - T, X1, 0.0, Z1, 0.0, TOP, E_OPEN, top_crest=True, high=X1)
_boards("E", boards_z, X1, 1)
wall_z("WallWing", WX, WX + T, 0.0, CZ + T, 0.0, TOP, [DOOR_COURT, DOOR_BALC] + V_OPEN, top_crest=True, high=WX)
_boards("V", boards_z, WX, -1)
wall_z("WallWest", 0.0, T, CZ, Z1, 0.0, TOP, [SLIDE_HOLE] + CORNER_W + W_OPEN, crested=CORNER_W, top_crest=True, high=0.0)
_boards("W", boards_z, 0.0, -1)

# ---------------- Slabs and the stair ----------------
# The wing's stair, against its east wall: lane A x 16.1..17.7 (flight 1, running south), lane B
# x 14.5..16.1 (flight 2, running north, out onto the roof).
LA = (16.1, X1 - T)
LB = (14.5, 16.1)
S0, S1 = 9.4, 14.4
HATCH = (LB[0], LB[1], S0, S0 + 3.6)
slab("Floor2", T, WX + T, CZ + T, Z1 - T, 4.0, [CAVE_FLOOR])
slab("Floor2", WX + T, X1 - T, T, Z1 - T, 4.0, [(LA[0], LA[1], S0, S1)])
slab("Roof", T, WX + T, CZ + T, Z1 - T, 8.0, [CAVE_ROOF, CORNER], mkey="roof")
slab("Roof", WX + T, X1 - T, T, Z1 - T, 8.0, [HATCH], mkey="roof")
ramp("FloorStairs1", "z", LA[0], LA[1], S0, S1, 0.0, 4.0)
ramp("FloorStairs2", "z", LB[0], LB[1], S1, S0, 4.0, 8.0)
for _x in (LB[0] + 0.08, LB[1] - 0.09):      # guardrails up both open sides of the roof flight
    stair_guard_col(_x, S1, S0, 4.0)
box("WallRail", 16.05, 16.15, 4.0, 5.0, S0, S1, "inner")
box("WallRail", HATCH[0] - 0.1, HATCH[0], 8.0, 9.0, HATCH[2], HATCH[3], "inner")
box("WallRail", HATCH[1], HATCH[1] + 0.1, 8.0, 9.0, HATCH[2], HATCH[3], "inner")
box("WallRail", HATCH[0] - 0.1, HATCH[1] + 0.1, 8.0, 9.0, HATCH[3], HATCH[3] + 0.1, "inner")
# The balcony walk along the upstairs doors, on posts; its rail is gone over the blast.
BALC = (0.0, WX, 8.0, CZ)   # 2 m deep: a clear run out of every upstairs door
slab("FloorBalcony", BALC[0], BALC[1], BALC[2], BALC[3], 4.0)   # a walkway: a floor, like the rooms behind it
RAIL_GAP = (5.2, 7.7)
box("WallRail", 0.0, RAIL_GAP[0], 4.0, 5.0, BALC[2], BALC[2] + 0.1, "inner")
box("WallRail", RAIL_GAP[1], WX, 4.0, 5.0, BALC[2], BALC[2] + 0.1, "inner")
box("WallRail", 0.0, 0.1, 4.0, 5.0, BALC[2] + 0.1, CZ, "inner")
POSTS = (0.1, 4.3, 8.6, 12.7)
for x in POSTS:
    box("Post", x - 0.1, x + 0.1, 0.0, 3.7, BALC[2], BALC[2] + 0.2, "wall")

# ---------------- Interior walls ----------------
for f in range(2):
    y0, y1 = 4 * f, 4 * f + 3.7
    wall_z("WallRoom", PARTS[0], PARTS[0] + T, CZ + T, Z1 - T, y0, y1, [], mkey="inner")
    wall_z("WallRoom", PARTS[1], PARTS[1] + T, CZ + T, Z1 - T, y0, y1, [LINK] if f == 0 else [], mkey="inner")
    wall_z("WallRoom", WX, WX + T, CZ + T, Z1 - T, y0, y1, [], mkey="inner")
# Wing, ground: the lobby in front, the back office behind its counter wall (beside the stair).
OFFICE_DOOR = (13.6, 14.8, 0.0, 2.3)
wall_x("WallOffice", 9.1, 9.4, WX + T, LA[0], 0.0, 3.7, [OFFICE_DOOR], mkey="inner")
# keter, 2026-12-18: the office was open to the stair; a wall now closes it off.
SW0 = LA[0] - T
wall_z("WallStair", SW0, LA[0], 9.4, S1, 0.0, 3.7, [], mkey="inner")
# Wing, floor 2: room 205 in front; a landing behind it links the stair, the balcony door and 205.
DOOR_205 = (13.4, 14.6, 4.0, 6.3)   # clear of the roof flight's foot
wall_x("Wall205", 8.0, 8.3, WX + T, X1 - T, 4.0, 7.7, [DOOR_205], mkey="inner")

# ---------------- Markers ----------------
empty("Stair0", (14.5, 0.0, -1.0))
empty("Stair1", (16.9, 0.0, 8.4))
empty("Stair2", (16.9, 4.0, 15.3))
empty("Stair3", (15.3, 4.0, 15.3))
empty("RoofAccess", (15.3, 8.0, 8.4))
# The sign hangs high on the wing's street front.
empty("Sign", (15.45, 6.3, -0.02), 0.0)      # its frame clear of the wall's panels
# Labeled rooms (docs/decisions/2026-12-09-labeled-rooms-windows.md): the bar and the wing, tops
# 0.6 over the roof so the stair up to the hatch is still indoors.
room(T, WX, 0.0, TOP, CZ + T, Z1 - T)
room(WX + T, X1 - T, 0.0, TOP, T, Z1 - T)
if DETAIL:
    exec(open(PY + "motel_detail.py").read())
    hand_flush()
    finish_detail("motel")
else:
    ground_floor(T, WX + T, CZ + T, Z1 - T)
    ground_floor(WX + T, X1 - T, T, Z1 - T)
    finish("motel")
