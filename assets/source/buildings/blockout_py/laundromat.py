# SUDS-O-MAT, the small map's laundromat with two apartments over it
# (docs/decisions/2026-12-10-small-map-redesign.md). Footprint x 0..9, z 0..11, the street front
# at z 0. Ground: the wash hall (z 0.3..7.2) and a back strip (z 7.5..10.7): a corridor, the back
# room at its west end, the stair to the apartments along the back wall. Floor 2: a hall over the
# corridor, apartment A (west) and B (east) in front of it.
# Route through it (plan v5): in by the blown west wall of the wash hall, through the door in the
# back partition, out by the blown back wall of the back room, never straight across. A
# slide-only hole in the east wall at the corridor's end. Apartment B's front corner is torn
# open, apartment A's floor has caved into the wash hall. The stair stops at floor 2: the roof
# is no direct roof access.
# DETAIL = False builds the blockout (visible -convcol boxes); True keeps the same collision as
# invisible bodies and dresses it (laundromat_detail.py).
DETAIL = globals().get("DETAIL", True)
PY = __import__("os").path.expanduser("~/Documents/creation/assets/source/buildings/blockout_py/")
exec(open(PY + ("detail.py" if DETAIL else "lib.py")).read())
start((4.5, 0.0, 5.5), detail=DETAIL)
T = 0.3
X1, Z1 = 9.0, 11.0
PZ = 7.2     # the back partition's front face (0.3 thick), both floors
AX = 4.3     # floor 2: the wall between the apartments, its west face
TOP = 8.6    # parapet 0.6 over the roof
SL = (9.5, Z1 - T)   # the stair's lane (z): the corridor beside it is 1.9 m, a clear run out of every door
SX0, SX1 = 7.6, 2.6  # it climbs west from x 7.6 (y 0) to x 2.6 (y 4); its foot opens east onto the corridor's end

exec(open(PY + "window_mix.py").read())
WIN_SEED = 41
WIN_W = 0.7
# Slots: (side, floor, center along the wall). F the street front, S the back, W and E the sides.
WIN_SLOTS = ([("F", 0, 1.9), ("F", 0, 7.1), ("F", 1, 1.5), ("F", 1, 3.2), ("F", 1, 5.7)]
             + [("S", 1, 1.8), ("S", 1, 6.5)]
             + [("W", 1, 1.6), ("W", 1, 5.4), ("W", 1, 8.3)]
             + [("E", 0, 2.5), ("E", 0, 5.5), ("E", 1, 4.2), ("E", 1, 6.2)])
WIN_CLOSED = set()  # forced boarded by the sightline probe once the laundromat stands on the map
WIN_OPENED = set()
WIN_OPEN = set(mix_windows(WIN_SLOTS, WIN_SEED, closed=WIN_CLOSED, opened=WIN_OPENED))


def _wy(s, f):
    return (0.8, 2.6) if (s, f) == ("F", 0) else (4 * f + 1.0, 4 * f + 2.4)   # tall shop windows on the street


def _win(side):
    return [(c - WIN_W, c + WIN_W) + _wy(s, f) for (s, f, c) in WIN_SLOTS if s == side and (s, f, c) in WIN_OPEN]


def _boards(side, fn, face, out):
    for (s, f, c) in WIN_SLOTS:
        if s == side and (s, f, c) not in WIN_OPEN:
            y0, y1 = _wy(s, f)
            fn(face, c - WIN_W, c + WIN_W, y0, y1, out)


# ---------------- Openings ----------------
DOOR_FRONT = (3.9, 5.1, 0.0, 2.4)          # the street door, its glass door gone
BLOWN_W = [(2.0, 5.0, 0.0, 2.9), (2.6, 4.4, 2.9, 3.4)]    # the wash hall's west wall, blown in (along z)
DOOR_BACK = (3.4, 4.6, 0.0, 2.3)           # back partition: wash hall to the corridor
BLOWN_BACK = [(0.6, 2.5, 0.0, 2.8), (1.0, 2.1, 2.8, 3.3)]  # the back room's back wall, blown out
SLIDE_HOLE = (7.65, 8.65, 0.0, 1.25)       # back wall at the stair's foot, onto the back alley: slide-only (crouch height 1.01)
DOOR_A = (1.6, 2.8, 4.0, 6.3)              # floor 2, hall to apartment A
DOOR_B = (5.8, 7.0, 4.0, 6.3)              # floor 2, hall to apartment B
CORNER_F = [(6.6, X1, 5.0, TOP), (5.9, 6.6, 6.2, TOP)]    # apartment B's front corner, torn open
CORNER_E = [(0.0, 2.4, 5.0, TOP), (2.4, 3.1, 6.2, TOP)]
CORNER = (6.8, X1 - T, T, 2.2)             # the roof gone over it
CAVE_FLOOR = (1.4, 3.0, 3.0, 4.6)          # apartment A's floor, caved into the wash hall
F_OPEN, S_OPEN, W_OPEN, E_OPEN = _win("F"), _win("S"), _win("W"), _win("E")

# ---------------- Outer walls ----------------
wall_x("WallFront", 0.0, T, 0.0, X1, 0.0, TOP, [DOOR_FRONT] + CORNER_F + F_OPEN, top_crest=True, high=0.0)
_boards("F", boards_x, 0.0, -1)
wall_x("WallBack", Z1 - T, Z1, 0.0, X1, 0.0, TOP, BLOWN_BACK + [SLIDE_HOLE] + S_OPEN, top_crest=True, high=Z1)
_boards("S", boards_x, Z1, 1)
wall_z("WallWest", 0.0, T, 0.0, Z1, 0.0, TOP, BLOWN_W + W_OPEN, top_crest=True, high=0.0)
_boards("W", boards_z, 0.0, -1)
wall_z("WallEast", X1 - T, X1, 0.0, Z1, 0.0, TOP, CORNER_E + E_OPEN, top_crest=True, high=X1)
_boards("E", boards_z, X1, 1)

# ---------------- Slabs and the stair ----------------
STAIR_HOLE = (min(SX0, SX1), max(SX0, SX1), SL[0], SL[1])
slab("Floor2", T, X1 - T, T, Z1 - T, 4.0, [CAVE_FLOOR, STAIR_HOLE])
slab("Roof", T, X1 - T, T, Z1 - T, 8.0, [CORNER], mkey="roof")
ramp("FloorStairs1", "x", SL[0], SL[1], SX0, SX1, 0.0, 4.0)
# Rails round the stair hole on floor 2 (the stair arrives at its west end).
box("WallRail", STAIR_HOLE[0], STAIR_HOLE[1], 4.0, 5.0, SL[0] - 0.1, SL[0], "inner")
box("WallRail", STAIR_HOLE[1], STAIR_HOLE[1] + 0.1, 4.0, 5.0, SL[0] - 0.1, SL[1], "inner")
# The wall under the stair's open side (the corridor walks beside it).
wall_x("WallStair", SL[0] - 0.1, SL[0], STAIR_HOLE[0], STAIR_HOLE[1], 0.0, 3.7, [], mkey="inner")

# ---------------- Interior walls ----------------
wall_x("WallPart", PZ, PZ + T, T, X1 - T, 0.0, 3.7, [DOOR_BACK], mkey="inner")
wall_x("WallPart", PZ, PZ + T, T, X1 - T, 4.0, 7.7, [DOOR_A, DOOR_B], mkey="inner")
wall_z("WallApt", AX, AX + T, T, PZ, 4.0, 7.7, [], mkey="inner")

# ---------------- Markers ----------------
# The sign hangs between the shop windows and the apartments' sills.
empty("Sign", (4.5, 3.2, 0.0), 0.0)
# The way up to the apartments: street door, wash hall, the back door, the corridor, the stair.
empty("Stair0", (4.5, 0.0, -1.0))
empty("Stair1", (3.7, 0.0, 1.6))
empty("Stair2", (3.8, 0.0, 6.5))
empty("Stair3", (4.0, 0.0, 8.3))
empty("Stair4", (8.2, 0.0, 8.3))
empty("Stair5", (8.2, 0.0, 9.9))
empty("Stair6", (1.8, 4.0, 9.9))
room(T, X1 - T, 0.0, 8.0, T, Z1 - T)
if DETAIL:
    exec(open(PY + "laundromat_detail.py").read())
    hand_flush()
    finish_detail("laundromat")
else:
    ground_floor(T, X1 - T, T, Z1 - T)
    finish("laundromat")
